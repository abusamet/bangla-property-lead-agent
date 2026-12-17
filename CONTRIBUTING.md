# Contributing

Thanks for helping improve bangla-property-lead-agent.

## Setup

```bash
git clone https://github.com/abusamet/bangla-property-lead-agent.git
cd bangla-property-lead-agent
PYTHONPATH=src python -m unittest discover -s tests -v
```

No dependencies beyond Python 3.11+.

## Guidelines

- Add a test for every extraction or scoring change.
- New areas/spellings go in `src/bangla_property_lead_agent/lexicon.py`.
- Never commit real customer names, phone numbers, prices, or company data.
  Test fixtures must be obviously fictional.
- Keep the guardrails intact: the agent must never state price, discount,
  availability, approval status, or handover dates.
- One question at a time, mirrored language, warm and never pushy.
