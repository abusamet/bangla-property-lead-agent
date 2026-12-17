# Automation Workflow — Messenger/WhatsApp to CRM to Human

## Flow

1. **Inbound**: a lead messages your Facebook Page, WhatsApp number, or a
   website chat widget.
2. **Qualify**: pass each message to `LeadSession.handle()` (deterministic
   engine) or to an LLM running `prompts/system_agent.md`. Send back the
   `reply` — one question at a time, in the lead's language.
3. **Persist**: after every turn, upsert the CRM record with `fields`,
   `score`, `band`, `reasons`, and `missing_fields`.
4. **Route** on `recommended_action`:
   - `site_visit` / `office_visit` — create a visit task for the executive,
     attach `handoff_summary`, and confirm the time with the lead.
   - `callback` — create a call task with the phone number and summary.
   - `nurture` — add to a follow-up sequence; do not call aggressively.
   - `human_handoff` — stop automation immediately, notify an executive.
5. **Guardrail events**: when `guardrail_deferred` is set (price, approval,
   availability, handover questions), flag the CRM record so the executive
   answers that exact question first.

## Suggested CRM fields

| Field | Source |
|---|---|
| Name, Phone | `fields.name`, `fields.phone` |
| Intent, Location, Size | `fields.intent/location/size_katha/size_sqft` |
| Budget (BDT) | `fields.budget_bdt` |
| Timeline, Payment | `fields.timeline`, `fields.payment` |
| Band, Score, Reasons | `band`, `score`, `reasons` |
| Next action, Summary | `recommended_action`, `handoff_summary` |

## Safety notes

- A human approves any price, discount, or approval-status statement.
- Never collect advance payments through the automated chat.
- Sunday/off-day and calling-hour rules belong in your scheduler, not here.
