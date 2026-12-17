# SPDX-License-Identifier: MIT
"""LeadSession: deterministic one-question-at-a-time qualification engine."""

from __future__ import annotations

from typing import Any, Iterable

from .extract import detect_language, extract_fields, guardrail_topic, handoff_reason
from .lexicon import ACKS, DEFERRALS, HANDOFF_REPLIES, QUESTIONS

# Order in which missing fields are asked, one question at a time.
FIELD_ORDER = ("intent", "location", "size", "budget", "timeline",
               "payment", "phone", "visit_preference")

TIMELINE_POINTS = {
    "immediate": 25, "this_month": 20, "within_3_months": 12,
    "next_year": 4, "just_looking": 0,
}
VISIT_POINTS = {"site_visit": 15, "office_visit": 12, "callback": 6}


class LeadSession:
    """Qualify one property lead over a multi-turn conversation.

    >>> session = LeadSession()
    >>> result = session.handle("Ami Purbachal e 5 katha plot chai")
    >>> result["fields"]["location"]
    'Purbachal'
    """

    def __init__(self) -> None:
        self.fields: dict[str, Any] = {}
        self.language: str = "en"
        self.turns: int = 0
        self.handed_off: bool = False

    # -- scoring ---------------------------------------------------------
    def _score(self) -> tuple[int, list[str]]:
        f = self.fields
        score = 0
        reasons: list[str] = []
        checks = [
            ("intent" in f, 5, "intent known"),
            ("location" in f, 10, "location known"),
            ("size_katha" in f or "size_sqft" in f, 10, "size known"),
            ("budget_bdt" in f, 15, "budget shared"),
            ("payment" in f, 5, "payment preference known"),
            ("phone" in f, 15, "phone number shared"),
        ]
        for present, points, reason in checks:
            if present:
                score += points
                reasons.append(f"+{points} {reason}")
        timeline = f.get("timeline")
        if timeline in TIMELINE_POINTS:
            points = TIMELINE_POINTS[timeline]
            score += points
            reasons.append(f"+{points} timeline: {timeline}")
        visit = f.get("visit_preference")
        if visit in VISIT_POINTS:
            points = VISIT_POINTS[visit]
            score += points
            reasons.append(f"+{points} visit preference: {visit}")
        return min(score, 100), reasons

    @staticmethod
    def _band(score: int) -> str:
        if score >= 70:
            return "HOT"
        if score >= 40:
            return "WARM"
        return "COLD"

    def _missing(self) -> list[str]:
        f = self.fields
        missing = []
        for field in FIELD_ORDER:
            if field == "size":
                if "size_katha" not in f and "size_sqft" not in f:
                    missing.append(field)
            elif field == "budget":
                if "budget_bdt" not in f:
                    missing.append(field)
            elif field not in f:
                missing.append(field)
        return missing

    def _action(self, band: str) -> str:
        if self.handed_off:
            return "human_handoff"
        visit = self.fields.get("visit_preference")
        if visit == "site_visit" and band in ("HOT", "WARM"):
            return "site_visit"
        if visit == "office_visit" and band in ("HOT", "WARM"):
            return "office_visit"
        if band == "HOT" and "phone" in self.fields:
            return "site_visit"
        if band in ("HOT", "WARM") and "phone" in self.fields:
            return "callback"
        if visit == "callback" and "phone" in self.fields:
            return "callback"
        return "nurture"

    def handoff_summary(self) -> str:
        """One-paragraph summary a human executive can act on."""
        f = self.fields
        score, _ = self._score()
        parts = [f"Band {self._band(score)} (score {score}/100)"]
        labels = [
            ("name", "Name"), ("phone", "Phone"), ("intent", "Intent"),
            ("location", "Location"), ("size_katha", "Size (katha)"),
            ("size_sqft", "Size (sqft)"), ("budget_bdt", "Budget (BDT)"),
            ("timeline", "Timeline"), ("payment", "Payment"),
            ("visit_preference", "Visit preference"),
        ]
        for key, label in labels:
            if key in f:
                value = f[key]
                if key == "budget_bdt":
                    value = f"{value:,}"
                parts.append(f"{label}: {value}")
        missing = self._missing()
        if missing:
            parts.append("Still missing: " + ", ".join(missing))
        parts.append(f"Recommended action: {self._action(self._band(score))}")
        return " | ".join(parts)

    # -- main entry point ------------------------------------------------
    def handle(self, user_text: str) -> dict[str, Any]:
        """Process one lead message and return the agent's next step."""
        text = (user_text or "").strip()
        self.turns += 1
        if text:
            self.language = detect_language(text)
            self.fields.update(extract_fields(text))

        guardrail = guardrail_topic(text) if text else None
        handoff = handoff_reason(text) if text else None
        if handoff:
            self.handed_off = True

        score, reasons = self._score()
        band = self._band(score)
        missing = self._missing()
        next_field = missing[0] if missing else "schedule"
        next_question = QUESTIONS[next_field][self.language]

        if self.handed_off:
            reply = HANDOFF_REPLIES[self.language]
            next_question = None
        elif guardrail:
            reply = DEFERRALS[self.language]
            if missing:
                reply = f"{reply} {next_question}"
        elif not text:
            reply = QUESTIONS["intent"][self.language]
            next_question = reply
        elif missing:
            reply = f"{ACKS[self.language]} {next_question}"
        else:
            reply = next_question
            next_question = None

        return {
            "reply": reply,
            "language": self.language,
            "fields": dict(self.fields),
            "score": score,
            "band": band,
            "reasons": reasons,
            "missing_fields": missing,
            "next_question": next_question,
            "recommended_action": self._action(band),
            "guardrail_deferred": guardrail,
            "human_handoff": self.handed_off,
            "handoff_summary": self.handoff_summary(),
            "complete": not missing,
            "turns": self.turns,
        }


def qualify(messages: Iterable[str]) -> dict[str, Any]:
    """Run a whole conversation and return the final qualification result."""
    session = LeadSession()
    result: dict[str, Any] = session.handle("")
    replies: list[str] = []
    for message in messages:
        result = session.handle(message)
        replies.append(result["reply"])
    result = dict(result)
    result["replies"] = replies
    return result
