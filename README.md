<p align="center">
  <img src="assets/banner.svg" alt="bangla-property-lead-agent" width="100%">
</p>

# bangla-property-lead-agent

**Qualify Bangladesh property leads in Bangla, Banglish, and English — one question at a time, with transparent HOT/WARM/COLD scoring and human-handoff guardrails.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abusamet/bangla-property-lead-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/abusamet/bangla-property-lead-agent/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

## Why This Exists

Property leads in Bangladesh arrive on Messenger and WhatsApp in a mix of
Bangla script, Banglish ("ami 5 katha plot chai, budget 60 lakh, kisti te
nibo"), and English. Generic CRM forms and English-only chatbots miss the
budget, the katha size, and the timeline hiding in those messages — and an
agent that invents a price or an approval status creates real liability.

This is a deterministic, stdlib-only qualification engine: it extracts the
fields, scores the lead with reasons you can audit, asks exactly one next
question in the lead's own language, and defers price/approval/availability
questions to a human executive. No LLM API key is needed to run it; the
included `prompts/` let you deploy the same rules with an LLM instead.

## Key Features

- **Trilingual**: detects Bangla script, Banglish, and English per message and
  replies in the same language.
- **Extraction**: intent (plot/flat/apartment/commercial/land), location
  (Purbachal, Bashundhara, Uttara, Mirpur, Keraniganj, Savar, Gazipur,
  Chattogram, and more, with Bangla forms), size in katha or sqft, budget in
  BDT from lakh/crore phrasing (`60 lakh`, `১ কোটি`, `2.5 crore`), timeline,
  payment preference (installment/full/bank loan), validated BD mobile
  numbers (Bangla digits normalized), name hint, visit preference.
- **One question at a time**, in a fixed qualification order, warm and short.
- **Transparent scoring**: 0–100 with a reasons list, banded HOT (≥70),
  WARM (≥40), COLD — see the scoring table below.
- **Routing**: `site_visit`, `office_visit`, `callback`, `nurture`, or
  `human_handoff`, plus a one-paragraph `handoff_summary` for the executive.
- **Guardrails**: price, discount, availability, RAJUK/REHAB approval, and
  handover questions are deferred to a human; legal, negotiation, complaint,
  or angry leads trigger immediate human handoff.
- **CLI + library**: interactive demo, transcript simulation, JSON output.

## Architecture

<p align="center">
  <img src="assets/architecture.svg" alt="Architecture" width="100%">
</p>

Each lead message flows through extraction → scoring → next-question
selection, with guardrails checked on every turn. State lives in a
`LeadSession`; `qualify(messages)` runs a whole conversation at once.

## Quick Start

Not on PyPI yet — install from GitHub:

```bash
pip install git+https://github.com/abusamet/bangla-property-lead-agent.git
```

Or clone and run without installing:

```bash
git clone https://github.com/abusamet/bangla-property-lead-agent.git
cd bangla-property-lead-agent
PYTHONPATH=src python -m bangla_property_lead_agent --simulate examples/sample_conversations.txt
```

Real output:

```text
Lead : Assalamu alaikum, ami Purbachal e 5 katha plot kinte chai
Agent: Dhonnobad, note korechi. Apnar budget motamuti koto range er moddhe?
Lead : Budget 60 lakh, kisti te nibo, ei mashe kinte chai
Agent: Dhonnobad, note korechi. Apnar mobile number ta dile amader executive details niye call korte parben.
Lead : Amar nam Rahim Uddin, number 01712345678, site visit korte chai
Agent: Dhonnobad — amar dorkari info peye gechi. Amader executive shighroi poroborti step confirm korben.

Band HOT (score 95/100) | Name: Rahim Uddin | Phone: 01712345678 | Intent: plot | Location: Purbachal | Size (katha): 5 | Budget (BDT): 6,000,000 | Timeline: this_month | Payment: installment | Visit preference: site_visit | Recommended action: site_visit
```

Library use:

```python
from bangla_property_lead_agent import LeadSession

session = LeadSession()
result = session.handle("Ami Purbachal e 5 katha plot kinte chai")
print(result["reply"])               # next question, in Banglish
print(result["band"], result["score"])
print(result["handoff_summary"])     # for the human executive
```

Interactive demo (type as the lead):

```bash
bangla-property-lead-agent
bangla-property-lead-agent --simulate transcript.txt --json
```

## Scoring

| Signal | Points |
|---|---|
| Intent known | +5 |
| Location known | +10 |
| Size known (katha or sqft) | +10 |
| Budget shared | +15 |
| Payment preference known | +5 |
| Phone number shared | +15 |
| Timeline: immediate / this month / within 3 months / next year / just looking | +25 / +20 / +12 / +4 / +0 |
| Visit: site / office / callback | +15 / +12 / +6 |

Bands: **HOT ≥ 70**, **WARM ≥ 40**, **COLD < 40**. Every point appears in the
result's `reasons` list, so a human can audit why a lead scored as it did.

## Agentic Prompts & Automation

- [`prompts/system_agent.md`](prompts/system_agent.md) — full LLM system
  prompt mirroring the engine: one question at a time, mirror language,
  2–4 sentences, hard guardrails, CRM output schema.
- [`prompts/automation_workflow.md`](prompts/automation_workflow.md) —
  Messenger/WhatsApp → agent → CRM fields → routing → human handoff.
- [`prompts/reply_templates.md`](prompts/reply_templates.md) — Bangla,
  Banglish, and English templates for every step, deferral, and handoff.

## Honest Limitations

Rule-based lexicon, not ML: unusual spellings, new areas, or indirect phrasing
may not extract. Name capture is a pattern-based hint. Scoring weights are a
sensible default, not a trained model — tune them to your funnel. The engine
never states prices or approval status; that is deliberate, not a gap.

## Roadmap

- Configurable scoring weights and question order via a policy file
- More areas/districts and spelling variants from real (anonymized) chats
- Optional MCP server wrapper exposing `qualify` as a tool
- Webhook examples for Messenger and WhatsApp Cloud API

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New areas, spellings, and test cases
from anonymized real conversations are especially welcome — never commit real
customer names or numbers.

## License

MIT © 2026 Abu Samet Ibna Haque. See [LICENSE](LICENSE).
