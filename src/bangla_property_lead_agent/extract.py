# SPDX-License-Identifier: MIT
"""Deterministic extraction from Bangla/Banglish/English lead messages."""

from __future__ import annotations

import re
from typing import Any

from .lexicon import BANGLA_DIGITS, BANGLISH_MARKERS, INTENTS, LOCATIONS, NUMBER_WORDS

_NUM = r"(\d+(?:\.\d+)?)"


def normalize_digits(text: str) -> str:
    """Convert Bangla digits to ASCII digits."""
    return text.translate(BANGLA_DIGITS)


def detect_language(text: str) -> str:
    """Return 'bn', 'banglish', or 'en' for a message."""
    if re.search(r"[\u0980-\u09FF]", text):
        return "bn"
    words = set(re.findall(r"[a-z]+", text.lower()))
    if len(words & set(BANGLISH_MARKERS)) >= 2:
        return "banglish"
    if words & {"ami", "chai", "kisti", "ekhoni", "lagbe", "kinbo"}:
        return "banglish"
    return "en"


def extract_phone(text: str) -> str | None:
    """Extract and validate a Bangladeshi mobile number, or None."""
    cleaned = normalize_digits(text)
    match = re.search(r"(?:\+?880|0)?1[3-9](?:[\s-]?\d){8}", cleaned)
    if not match:
        return None
    digits = re.sub(r"\D", "", match.group(0))
    if digits.startswith("880"):
        digits = "0" + digits[3:]
    if len(digits) == 11 and re.fullmatch(r"01[3-9]\d{8}", digits):
        return digits
    return None


def _number_before(text: str, units: tuple[str, ...]) -> float | None:
    """Find '<number|word> <unit>' in normalized lowercase text."""
    unit_alt = "|".join(re.escape(u) for u in units)
    # No \b after the unit: Bangla units can end in a vowel sign (কাঠা).
    match = re.search(_NUM + r"\s*(?:" + unit_alt + r")(?![a-z])", text)
    if match:
        return float(match.group(1))
    word_alt = "|".join(sorted((re.escape(w) for w in NUMBER_WORDS), key=len, reverse=True))
    match = re.search(r"(?:^|\s)(" + word_alt + r")\s*(?:" + unit_alt + r")(?![a-z])", text)
    if match:
        return NUMBER_WORDS[match.group(1)]
    return None


def extract_budget(text: str) -> tuple[int | None, str | None]:
    """Return (budget_bdt, matched_text) parsing lakh/crore/taka amounts."""
    norm = normalize_digits(text).lower()
    patterns = [
        (_NUM + r"\s*(crore|কোটি)", 10_000_000),
        (_NUM + r"\s*(lakh|lac|লক্ষ|লাখ)", 100_000),
        (_NUM + r"\s*(thousand|hajar|হাজার)", 1_000),
    ]
    for pattern, multiplier in patterns:
        match = re.search(pattern, norm)
        if match:
            return int(round(float(match.group(1)) * multiplier)), match.group(0)
    # Word amounts: "ek crore", "pach lakh"
    word_alt = "|".join(sorted((re.escape(w) for w in NUMBER_WORDS), key=len, reverse=True))
    match = re.search(r"(?:^|\s)(" + word_alt + r")\s*(crore|কোটি|lakh|lac|লক্ষ|লাখ)(?![a-z])", norm)
    if match:
        mult = 10_000_000 if match.group(2) in ("crore", "কোটি") else 100_000
        return int(NUMBER_WORDS[match.group(1)] * mult), match.group(0)
    # Plain taka amount, e.g. "5000000 tk", "৳৫০,০০,০০০", "taka 4500000"
    match = re.search(r"(?:tk|taka|৳|টাকা)\s*([\d,]{5,})|([\d,]{5,})\s*(?:tk|taka|টাকা)", norm)
    if match:
        raw = (match.group(1) or match.group(2)).replace(",", "")
        if raw.isdigit() and int(raw) >= 10_000:
            return int(raw), match.group(0)
    return None, None


def extract_fields(text: str) -> dict[str, Any]:
    """Extract any lead fields present in one message."""
    norm = normalize_digits(text).lower()
    fields: dict[str, Any] = {}

    for intent, aliases in INTENTS.items():
        if any(alias in norm for alias in aliases):
            fields["intent"] = intent
            break

    for canonical, aliases in LOCATIONS.items():
        if canonical == "Dhaka":
            continue  # prefer a specific area over the city name
        if any(alias in norm for alias in aliases):
            fields["location"] = canonical
            break
    else:
        if any(alias in norm for alias in LOCATIONS["Dhaka"]):
            fields["location"] = "Dhaka"

    katha = _number_before(norm, ("katha", "কাঠা"))
    if katha is not None:
        fields["size_katha"] = int(katha) if katha == int(katha) else katha
    sqft = _number_before(norm, ("sqft", "sq ft", "sft", "square feet", "স্কয়ার ফুট"))
    if sqft is not None:
        fields["size_sqft"] = int(sqft)

    budget, budget_text = extract_budget(text)
    if budget is not None:
        fields["budget_bdt"] = budget
        fields["budget_text"] = budget_text

    timeline_rules = [
        ("just_looking", ("just looking", "just dekhchi", "just dekhtechi",
                          "শুধু দেখছি", "এমনি দেখছি", "no hurry", "tara nai")),
        ("immediate", ("urgent", "ekhoni", "ekhon e", "asap", "immediately",
                       "এখনই", "জরুরি", "taratar i", "taratari")),
        ("this_month", ("this month", "ei mashe", "এই মাসে", "within a month")),
        ("within_3_months", ("3 month", "three month", "tin mash", "৩ মাস",
                             "few month", "koyek mash", "কয়েক মাস", "2 month",
                             "dui mash", "6 month", "choy mash")),
        ("next_year", ("next year", "agami bochor", "আগামী বছর", "samner bochor",
                       "next bochor")),
    ]
    for label, markers in timeline_rules:
        if any(marker in norm for marker in markers):
            fields["timeline"] = label
            break

    payment_rules = [
        ("bank_loan", ("bank loan", "loan", "লোন", "ব্যাংক লোন")),
        ("installment", ("installment", "kisti", "কিস্তি", "emi")),
        ("full_payment", ("full payment", "cash", "one time payment",
                          "ফুল পেমেন্ট", "নগদ", "ekbare")),
    ]
    for label, markers in payment_rules:
        if any(marker in norm for marker in markers):
            fields["payment"] = label
            break

    visit_rules = [
        ("site_visit", ("site visit", "site dekhte", "সাইট ভিজিট", "project dekhte",
                        "visit korte", "dekhte asbo", "দেখতে আসব")),
        ("office_visit", ("office visit", "office e asbo", "অফিসে আসব",
                          "office ashte", "office e jabo")),
        ("callback", ("call koren", "call me", "callback", "কল করুন",
                      "phone e bolen", "call diye")),
    ]
    for label, markers in visit_rules:
        if any(marker in norm for marker in markers):
            fields["visit_preference"] = label
            break

    phone = extract_phone(text)
    if phone:
        fields["phone"] = phone

    name_match = re.search(
        r"(?:amar nam|amr nam|my name is|name\s*[:\-]|আমার নাম)\s*"
        r"([A-Za-z\u0980-\u09FF]+(?:\s+[A-Za-z\u0980-\u09FF]+){0,2})",
        normalize_digits(text), re.IGNORECASE)
    if name_match:
        name = name_match.group(1).strip(" .,।")
        stop = {"ami", "i", "plot", "flat", "ekta", "একটা"}
        if name and name.lower() not in stop:
            fields["name"] = name.title() if name.isascii() else name

    return fields


GUARDRAIL_MARKERS = (
    "rajuk", "rehab", "approval", "approved", "অনুমোদন", "রাজউক",
    "discount", "ছাড়", "handover", "হ্যান্ডওভার", "possession",
    "per katha koto", "katha koto", "dam koto", "price koto",
    "price per", "দাম কত", "কাঠা কত", "available ache", "available ase",
    "ki available", "is it available", "still available",
)

HANDOFF_MARKERS = (
    "lawyer", "legal", "court", "mamla", "মামলা", "আইনজীবী",
    "fraud", "cheat", "scam", "প্রতারণা", "complain", "complaint",
    "অভিযোগ", "rag", "birokto", "angry", "final dam", "last price",
    "negotiat", "loan approve hobe", "guarantee",
)


def guardrail_topic(text: str) -> str | None:
    """Return the sensitive topic asked about, if any."""
    norm = normalize_digits(text).lower()
    for marker in GUARDRAIL_MARKERS:
        if marker in norm:
            return marker
    if re.search(r"\b(price|dam)\b.*\?", norm) or norm.strip().endswith("dam koto"):
        return "price"
    return None


def handoff_reason(text: str) -> str | None:
    """Return why a human must take over, if triggered."""
    norm = normalize_digits(text).lower()
    for marker in HANDOFF_MARKERS:
        if marker in norm:
            return marker
    return None
