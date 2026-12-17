"""Rule-based checks for UK marketing copy.

Each rule looks for wording that often breaks UK advertising or privacy rules,
and explains which rule it relates to and how to fix it.
A flag means "check this", not "this is illegal".
"""
import re


def has(pattern, text):
    """True if the pattern appears anywhere in the text (ignoring capitals)."""
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


RULES = [
    {
        "name": "Urgency or limited-time claim",
        "check": lambda text, channel: has(
            r"only (today|tonight)|today only|ends (tonight|soon|in)|last chance|"
            r"limited time|hurry|only \d+ left|while stocks last|selling fast", text),
        "rule": "CAP Code 3.30",
        "why": "You must not falsely say an offer is only available for a limited time to rush people.",
        "fix": "Only use this if the deadline or stock limit is real, and be ready to prove it.",
    },
    {
        "name": "'Free' claim",
        "check": lambda text, channel: has(r"\bfree\b", text),
        "rule": "CAP Code 3.23 and 3.24",
        "why": "'Free' is only allowed if people pay nothing beyond the unavoidable cost of responding or delivery.",
        "fix": "Make sure there are no hidden costs, and state any conditions clearly.",
    },
    {
        "name": "Price shown without VAT",
        "check": lambda text, channel: has(r"ex\.? ?vat|excluding vat|\+ ?vat|plus vat", text),
        "rule": "CAP Code 3.18",
        "why": "Prices shown to consumers must include VAT and other charges that most buyers pay.",
        "fix": "Show the full price including VAT, unless the ad is only for business buyers.",
    },
    {
        "name": "Claim that needs evidence",
        "check": lambda text, channel: has(
            r"\bbest\b|\bno\.? ?1\b|number one|#1\b|\bcheapest\b|\bguaranteed\b|"
            r"100%|clinically proven|proven to|won't be beaten|can't beat|unbeatable|lowest price", text),
        "rule": "CAP Code 3.7 and 3.11",
        "why": "Objective or 'best' claims need documentary evidence, and you must not exaggerate what a product does.",
        "fix": "Keep the evidence on file, or soften the claim (for example 'one of our most popular').",
    },
    {
        "name": "Paid post not labelled as an ad",
        "check": lambda text, channel: channel == "social" and has(
            r"use (my )?code|discount code|link in bio|comment \"?link|dm me for|affiliate|"
            r"commission|gifted|sponsored|in partnership with|#collab", text)
            and not has(r"#ad\b|\bad\s*[:|]|\badvert\b", text),
        "rule": "CAP Code Section 2",
        "why": "Marketing must be obviously identifiable as marketing, including influencer and affiliate posts.",
        "fix": "Add a clear label like '#ad' or 'Ad' at the start of the post.",
    },
    {
        "name": "Marketing email with no unsubscribe option",
        "check": lambda text, channel: channel == "email" and not has(r"unsubscribe|opt out|opt-out", text),
        "rule": "PECR regulations 22 and 23",
        "why": "Every marketing email must give a simple, free way to opt out, and say who it's from.",
        "fix": "Add an unsubscribe link and your business name and contact details.",
    },
    {
        "name": "Consent assumed, not given",
        "check": lambda text, channel: has(
            r"you agree to receive|we('| wi)ll add you to|automatically (be )?(subscribed|signed up|added)|"
            r"by (signing up|registering|entering).{0,40}marketing", text),
        "rule": "UK GDPR Article 7; PECR regulation 22",
        "why": "Consent to marketing must be a clear, separate opt-in, not bundled into signing up.",
        "fix": "Use an unticked opt-in box for marketing, separate from your terms.",
    },
]


def run_rules(text, channel="ad"):
    """Returns the list of rules this copy triggers. channel is 'ad', 'email' or 'social'."""
    return [rule for rule in RULES if rule["check"](text, channel)]


if __name__ == "__main__":
    tests = [
        ("social", "Obsessed with my new trainers! Use my code NAOMI20 for 20% off, link in bio"),
        ("email", "Hi Sarah, our BEST ever sale ends tonight! Free delivery on all orders. "
                  "By signing up you agree to receive marketing from us."),
        ("ad", "Book a table for Friday. Mains from £12, including VAT."),
    ]
    for channel, text in tests:
        print(f"\n[{channel.upper()}] {text}")
        flags = run_rules(text, channel)
        if not flags:
            print("  No issues found.")
        for rule in flags:
            print(f"  FLAG: {rule['name']} ({rule['rule']})")
            print(f"        Fix: {rule['fix']}")