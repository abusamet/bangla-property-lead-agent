# SPDX-License-Identifier: MIT
"""Tests for extraction, scoring, guardrails, and language handling."""

import unittest

from bangla_property_lead_agent import LeadSession, detect_language, extract_fields, qualify


class TestExtraction(unittest.TestCase):
    def test_budget_lakh(self):
        self.assertEqual(extract_fields("budget 50 lakh")["budget_bdt"], 5_000_000)

    def test_budget_lac_spelling(self):
        self.assertEqual(extract_fields("80 lac porjonto")["budget_bdt"], 8_000_000)

    def test_budget_crore_decimal(self):
        self.assertEqual(extract_fields("2.5 crore")["budget_bdt"], 25_000_000)

    def test_budget_bangla_crore(self):
        self.assertEqual(extract_fields("বাজেট ১ কোটি")["budget_bdt"], 10_000_000)

    def test_budget_bangla_digits_lakh(self):
        self.assertEqual(extract_fields("৬০ লাখ টাকা")["budget_bdt"], 6_000_000)

    def test_budget_plain_taka(self):
        self.assertEqual(extract_fields("5000000 tk")["budget_bdt"], 5_000_000)

    def test_katha_digits(self):
        self.assertEqual(extract_fields("5 katha plot")["size_katha"], 5)

    def test_katha_bangla(self):
        self.assertEqual(extract_fields("৫ কাঠা প্লট")["size_katha"], 5)

    def test_katha_word(self):
        self.assertEqual(extract_fields("tin katha jomi")["size_katha"], 3)

    def test_sqft(self):
        self.assertEqual(extract_fields("1200 sqft flat")["size_sqft"], 1200)

    def test_intent_plot(self):
        self.assertEqual(extract_fields("plot kinte chai")["intent"], "plot")

    def test_intent_flat_bangla(self):
        self.assertEqual(extract_fields("ফ্ল্যাট খুঁজছি")["intent"], "flat")

    def test_intent_commercial(self):
        self.assertEqual(extract_fields("commercial space lagbe")["intent"], "commercial")

    def test_location_specific_over_dhaka(self):
        fields = extract_fields("Dhaka r moddhe Mirpur e flat chai")
        self.assertEqual(fields["location"], "Mirpur")

    def test_location_bangla(self):
        self.assertEqual(extract_fields("পূর্বাচল এলাকায়")["location"], "Purbachal")

    def test_timeline_immediate(self):
        self.assertEqual(extract_fields("ekhoni kinte chai")["timeline"], "immediate")

    def test_timeline_just_looking(self):
        self.assertEqual(extract_fields("just looking for now")["timeline"], "just_looking")

    def test_timeline_next_year(self):
        self.assertEqual(extract_fields("agami bochor kinbo")["timeline"], "next_year")

    def test_payment_installment(self):
        self.assertEqual(extract_fields("kisti te nibo")["payment"], "installment")

    def test_payment_bank_loan(self):
        self.assertEqual(extract_fields("bank loan e nibo")["payment"], "bank_loan")

    def test_payment_full(self):
        self.assertEqual(extract_fields("full payment korbo")["payment"], "full_payment")

    def test_phone_plain(self):
        self.assertEqual(extract_fields("number 01712345678")["phone"], "01712345678")

    def test_phone_international(self):
        self.assertEqual(extract_fields("+8801812345678")["phone"], "01812345678")

    def test_phone_bangla_digits(self):
        self.assertEqual(extract_fields("নম্বর ০১৯১২৩৪৫৬৭৮")["phone"], "01912345678")

    def test_phone_invalid_prefix_rejected(self):
        self.assertNotIn("phone", extract_fields("number 01212345678"))

    def test_name_hint(self):
        self.assertEqual(extract_fields("amar nam Rahim Uddin")["name"], "Rahim Uddin")

    def test_visit_site(self):
        fields = extract_fields("site visit korte chai")
        self.assertEqual(fields["visit_preference"], "site_visit")


class TestLanguage(unittest.TestCase):
    def test_bangla_script(self):
        self.assertEqual(detect_language("আমি প্লট কিনতে চাই"), "bn")

    def test_banglish(self):
        self.assertEqual(detect_language("ami plot kinte chai"), "banglish")

    def test_english(self):
        self.assertEqual(detect_language("I am looking for a flat"), "en")


class TestSession(unittest.TestCase):
    def test_one_question_at_a_time_order(self):
        session = LeadSession()
        result = session.handle("hello")
        self.assertEqual(result["missing_fields"][0], "intent")
        self.assertIn("plot", result["next_question"])
        result = session.handle("plot chai")
        self.assertEqual(result["missing_fields"][0], "location")

    def test_next_question_in_lead_language_bn(self):
        result = LeadSession().handle("আমি প্লট কিনতে চাই")
        self.assertEqual(result["language"], "bn")
        self.assertIn("এলাকায়", result["next_question"])

    def test_next_question_in_lead_language_banglish(self):
        result = LeadSession().handle("ami plot kinte chai")
        self.assertIn("Kon area", result["next_question"])

    def test_hot_band_and_site_visit(self):
        result = qualify([
            "Ami Purbachal e 5 katha plot kinte chai",
            "Budget 60 lakh, kisti te nibo, ei mashe kinte chai",
            "Amar nam Rahim Uddin, number 01712345678, site visit korte chai",
        ])
        self.assertEqual(result["band"], "HOT")
        self.assertGreaterEqual(result["score"], 70)
        self.assertEqual(result["recommended_action"], "site_visit")
        self.assertTrue(result["complete"])

    def test_warm_band(self):
        result = qualify([
            "আমি উত্তরা এলাকায় ১২০০ স্কয়ার ফুট ফ্ল্যাট খুঁজছি",
            "বাজেট ১ কোটি, ব্যাংক লোনে নিব, কয়েক মাসের মধ্যে",
        ])
        self.assertEqual(result["band"], "WARM")

    def test_cold_band_just_looking(self):
        result = qualify(["Hi, just looking at flats in Dhaka for now"])
        self.assertEqual(result["band"], "COLD")
        self.assertEqual(result["recommended_action"], "nurture")

    def test_guardrail_price_question_defers(self):
        result = LeadSession().handle("Bhai per katha koto?")
        self.assertIsNotNone(result["guardrail_deferred"])
        self.assertIn("executive", result["reply"])

    def test_guardrail_approval_question_defers(self):
        result = LeadSession().handle("RAJUK approval ache ki?")
        self.assertIsNotNone(result["guardrail_deferred"])

    def test_handoff_on_legal(self):
        result = LeadSession().handle("I want to talk to my lawyer about this")
        self.assertTrue(result["human_handoff"])
        self.assertEqual(result["recommended_action"], "human_handoff")

    def test_handoff_on_complaint(self):
        result = LeadSession().handle("eta fraud mone hocche, complain korbo")
        self.assertTrue(result["human_handoff"])

    def test_empty_input_asks_intent(self):
        result = LeadSession().handle("")
        self.assertEqual(result["score"], 0)
        self.assertIsNotNone(result["next_question"])

    def test_reasons_are_transparent(self):
        result = qualify(["Mirpur e 3 katha plot, budget 40 lakh"])
        self.assertTrue(any("budget" in r for r in result["reasons"]))

    def test_handoff_summary_contains_band(self):
        result = qualify(["Mirpur e plot chai"])
        self.assertIn("Band", result["handoff_summary"])


if __name__ == "__main__":
    unittest.main()
