"""AI Marketing Compliance Checker.

1. Removes personal data from the copy (pii.py)
2. Runs the UK rule checks (rules.py)
3. Asks Claude for a second opinion and a safer rewrite
4. Prints one report
"""
import os
import sys

from dotenv import load_dotenv

from pii import strip_personal_data
from rules import run_rules

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file

MODEL = "claude-sonnet-5-5"

PROMPT = """You are a UK marketing compliance reviewer. Review this {channel} copy
against the CAP Code, PECR and UK GDPR.

Our rule checker already flagged: {flags}

Reply in this exact format, plain text, no more than 150 words:
RISK: Low, Medium or High
ISSUES: one line per issue, naming the rule
SAFER VERSION: a rewrite that keeps the same energy but fixes the issues

Copy to review:
{copy}"""


def ai_review(copy, channel, flags):
    """Sends the cleaned copy to Claude and returns its review."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        return "AI review skipped: no ANTHROPIC_API_KEY found in .env"
    import anthropic
    client = anthropic.Anthropic()
    message = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": PROMPT.format(
            channel=channel,
            flags=", ".join(r["name"] for r in flags) or "nothing",
            copy=copy,
        )}],
    )
    return "".join(b.text for b in message.content if b.type == "text")


def check(copy, channel="ad"):
    """Runs the full check and prints the report."""
    clean, removed = strip_personal_data(copy)
    flags = run_rules(clean, channel)

    print("=" * 60)
    print(f"CHANNEL: {channel.upper()}")
    print(f"COPY:    {clean}")
    print(f"PERSONAL DATA REMOVED: {', '.join(removed) or 'none'}")
    print("-" * 60)
    print("RULE CHECKS")
    if not flags:
        print("  No issues found.")
    for rule in flags:
        print(f"  FLAG: {rule['name']} ({rule['rule']})")
        print(f"        Fix: {rule['fix']}")
    print("-" * 60)
    print("AI REVIEW")
    print(ai_review(clean, channel, flags))
    print("=" * 60)


if __name__ == "__main__":
    # Usage: python checker.py email "your copy here"
    if len(sys.argv) >= 3:
        check(sys.argv[2], sys.argv[1])
    else:
        check("Our BEST ever sale ends tonight! Free delivery. "
              "Questions? Email jane.doe@example.com", "email")