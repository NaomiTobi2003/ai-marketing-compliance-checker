# AI Marketing Compliance Checker

A Python tool that checks UK marketing copy (ads, emails and social posts) for common compliance risks before it goes live, then uses Claude to suggest a safer rewrite.

Built by Naomi Ogunniran as part of my work on growth marketing that turns customer data into revenue, with AI automation and compliance built in.

## What it does

1. **Removes personal data first.** Emails, UK phone numbers, postcodes and card numbers are stripped before anything is sent to the AI model (`pii.py`).
2. **Runs rule checks.** It flags wording linked to the UK CAP Code, PECR and UK GDPR, and names the rule each time (`rules.py`).
3. **Gets an AI review.** Claude gives a risk level, lists the issues and writes a compliant version that keeps the same energy (`checker.py`).

## What it checks

| Check | Rule |
|---|---|
| False urgency ("ends tonight", "only 3 left") | CAP Code 3.31 |
| "Free" claims | CAP Code 3.23 and 3.24 |
| Prices shown without VAT | CAP Code 3.18 |
| "Best", "No.1", "guaranteed" and similar claims | CAP Code 3.7 and 3.11 |
| Influencer or affiliate posts with no #ad | CAP Code Section 2 |
| Marketing emails with no unsubscribe option | PECR regulations 22 and 23 |
| Consent bundled into sign-up | UK GDPR Article 7, PECR regulation 22 |

## How to run it

```
pip install -r requirements.txt
```

Create a `.env` file with your own key:

```
ANTHROPIC_API_KEY=your-key-here
```

Then run:

```
python checker.py email "Our BEST ever sale ends tonight! Free delivery."
python checker.py social "Gifted trainers! Use my code NAOMI20, link in bio"
python checker.py ad "Book a table for Friday. Mains from £12, including VAT."
```

## Example output

```
RULE CHECKS
  FLAG: Urgency or limited-time claim (CAP Code 3.31)
  FLAG: 'Free' claim (CAP Code 3.23 and 3.24)
  FLAG: Claim that needs evidence (CAP Code 3.7 and 3.11)
  FLAG: Marketing email with no unsubscribe option (PECR regulations 22 and 23)
AI REVIEW
  RISK, ISSUES and a SAFER VERSION of the copy
```

## Limits

This is a first check, not legal advice. A flag means "check this", not "this is illegal". Rules are matched by keywords, so the AI review is there to catch context the rules miss.

## Licence

MIT