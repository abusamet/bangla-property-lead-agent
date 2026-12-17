# SPDX-License-Identifier: MIT
"""Runnable demo: three fictional leads, three bands."""

from bangla_property_lead_agent import qualify

LEADS = {
    "HOT (Banglish plot buyer)": [
        "Assalamu alaikum, ami Purbachal e 5 katha plot kinte chai",
        "Budget 60 lakh, kisti te nibo, ei mashe kinte chai",
        "Amar nam Rahim Uddin, number 01712345678, site visit korte chai",
    ],
    "WARM (Bangla flat seeker)": [
        "আমি উত্তরা এলাকায় ১২০০ স্কয়ার ফুট ফ্ল্যাট খুঁজছি",
        "বাজেট ১ কোটি, ব্যাংক লোনে নিব, কয়েক মাসের মধ্যে কিনতে চাই",
    ],
    "COLD (English, just looking)": [
        "Hi, just looking at flats in Dhaka for now, no hurry",
    ],
}

if __name__ == "__main__":
    for title, messages in LEADS.items():
        result = qualify(messages)
        print(f"\n== {title} ==")
        for message, reply in zip(messages, result["replies"]):
            print(f"Lead : {message}")
            print(f"Agent: {reply}")
        print(result["handoff_summary"])
