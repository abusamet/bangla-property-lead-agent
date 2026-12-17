# SPDX-License-Identifier: MIT
"""Lexicons for Bangla / Banglish / English real-estate lead messages."""

from __future__ import annotations

BANGLA_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

NUMBER_WORDS: dict[str, float] = {
    "ek": 1, "akta": 1, "ekta": 1, "one": 1, "এক": 1, "একটা": 1,
    "dui": 2, "duita": 2, "two": 2, "দুই": 2, "দুইটা": 2, "দুটি": 2,
    "tin": 3, "tinta": 3, "three": 3, "তিন": 3, "তিনটা": 3,
    "char": 4, "charta": 4, "four": 4, "চার": 4, "চারটা": 4,
    "pach": 5, "pachta": 5, "five": 5, "পাঁচ": 5, "পাঁচটা": 5,
    "choy": 6, "six": 6, "ছয়": 6,
    "shat": 7, "seven": 7, "সাত": 7,
    "at": 8, "eight": 8, "আট": 8,
    "noy": 9, "nine": 9, "নয়": 9,
    "dosh": 10, "ten": 10, "দশ": 10,
    "half": 0.5, "আধা": 0.5,
}

INTENTS: dict[str, tuple[str, ...]] = {
    "plot": ("plot", "প্লট"),
    "flat": ("flat", "ফ্ল্যাট"),
    "apartment": ("apartment", "অ্যাপার্টমেন্ট", "এপার্টমেন্ট"),
    "commercial": ("commercial", "shop", "showroom", "office space",
                   "কমার্শিয়াল", "দোকান", "শোরুম"),
    "land": ("land", "jomi", "জমি"),
}

LOCATIONS: dict[str, tuple[str, ...]] = {
    "Purbachal": ("purbachal", "পূর্বাচল"),
    "Bashundhara": ("bashundhara", "বসুন্ধরা"),
    "Uttara": ("uttara", "উত্তরা"),
    "Mirpur": ("mirpur", "মিরপুর"),
    "Dhanmondi": ("dhanmondi", "ধানমন্ডি"),
    "Mohammadpur": ("mohammadpur", "মোহাম্মদপুর"),
    "Gulshan": ("gulshan", "গুলশান"),
    "Banani": ("banani", "বনানী"),
    "Badda": ("badda", "বাড্ডা"),
    "Rampura": ("rampura", "রামপুরা"),
    "Jatrabari": ("jatrabari", "যাত্রাবাড়ী"),
    "Keraniganj": ("keraniganj", "কেরানীগঞ্জ"),
    "Savar": ("savar", "সাভার"),
    "Gazipur": ("gazipur", "গাজীপুর"),
    "Narayanganj": ("narayanganj", "নারায়ণগঞ্জ"),
    "Chattogram": ("chattogram", "chittagong", "চট্টগ্রাম"),
    "Khulna": ("khulna", "খুলনা"),
    "Rajshahi": ("rajshahi", "রাজশাহী"),
    "Sylhet": ("sylhet", "সিলেট"),
    "Barishal": ("barishal", "বরিশাল"),
    "Rangpur": ("rangpur", "রংপুর"),
    "Cumilla": ("cumilla", "comilla", "কুমিল্লা"),
    "Mymensingh": ("mymensingh", "ময়মনসিংহ"),
    "Cox's Bazar": ("cox's bazar", "coxs bazar", "কক্সবাজার"),
    "Dhaka": ("dhaka", "ঢাকা"),
}

BANGLISH_MARKERS = (
    "ami", "amar", "chai", "lagbe", "koto", "kisti", "taka", "katha",
    "ekhoni", "ekhon", "joldi", "dekhtesi", "dekhte", "kinbo", "kinte",
    "ache", "ase", "hobe", "bolen", "janaben", "bhai", "apu", "vai",
    "mashe", "bochor", "pore", "age", "dorkar", "nite", "asbo", "jabo",
)

QUESTIONS: dict[str, dict[str, str]] = {
    "intent": {
        "en": "Are you looking for a plot, a flat/apartment, commercial space, or land?",
        "banglish": "Apni ki plot, flat/apartment, commercial space, naki jomi khujchen?",
        "bn": "আপনি কি প্লট, ফ্ল্যাট/অ্যাপার্টমেন্ট, কমার্শিয়াল স্পেস, নাকি জমি খুঁজছেন?",
    },
    "location": {
        "en": "Which area are you interested in?",
        "banglish": "Kon area te khujchen?",
        "bn": "কোন এলাকায় খুঁজছেন?",
    },
    "size": {
        "en": "What size are you thinking of — for example, how many katha, or how many square feet for a flat?",
        "banglish": "Koto size khujchen — jemon koto katha, ba flat hole koto square feet?",
        "bn": "কত সাইজ খুঁজছেন — যেমন কত কাঠা, বা ফ্ল্যাট হলে কত স্কয়ার ফুট?",
    },
    "budget": {
        "en": "What is your approximate budget range?",
        "banglish": "Apnar budget motamuti koto range er moddhe?",
        "bn": "আপনার বাজেট মোটামুটি কত রেঞ্জের মধ্যে?",
    },
    "timeline": {
        "en": "When are you planning to buy — soon, within a few months, or just exploring for now?",
        "banglish": "Kobe nagad kinte chan — ekhoni, koyek masher moddhe, naki ekhon just dekhchen?",
        "bn": "কবে নাগাদ কিনতে চান — এখনই, কয়েক মাসের মধ্যে, নাকি এখন শুধু দেখছেন?",
    },
    "payment": {
        "en": "Would you prefer installments, full payment, or a bank loan?",
        "banglish": "Apni ki kisti, full payment, naki bank loan e nite chan?",
        "bn": "আপনি কি কিস্তি, ফুল পেমেন্ট, নাকি ব্যাংক লোনে নিতে চান?",
    },
    "phone": {
        "en": "Could you share your mobile number so our executive can call you with the details?",
        "banglish": "Apnar mobile number ta dile amader executive details niye call korte parben.",
        "bn": "আপনার মোবাইল নম্বরটা দিলে আমাদের এক্সিকিউটিভ বিস্তারিত নিয়ে কল করতে পারবেন।",
    },
    "visit_preference": {
        "en": "Would you like a site visit, an office visit, or a callback first?",
        "banglish": "Apni ki site visit, office visit, naki age ekta callback chan?",
        "bn": "আপনি কি সাইট ভিজিট, অফিস ভিজিট, নাকি আগে একটা কলব্যাক চান?",
    },
    "schedule": {
        "en": "Thank you — I have what I need. Our executive will confirm the next step with you shortly.",
        "banglish": "Dhonnobad — amar dorkari info peye gechi. Amader executive shighroi poroborti step confirm korben.",
        "bn": "ধন্যবাদ — আমার দরকারি তথ্য পেয়ে গেছি। আমাদের এক্সিকিউটিভ শীঘ্রই পরবর্তী ধাপ নিশ্চিত করবেন।",
    },
}

ACKS: dict[str, str] = {
    "en": "Thank you, noted.",
    "banglish": "Dhonnobad, note korechi.",
    "bn": "ধন্যবাদ, নোট করেছি।",
}

DEFERRALS: dict[str, str] = {
    "en": "I don't want to give you a wrong figure on price, availability, approval or handover — our executive will confirm that directly with you.",
    "banglish": "Dam, availability, approval ba handover niye bhul info dite chai na — amader executive apnake shorashori confirm korben.",
    "bn": "দাম, অ্যাভেইলেবিলিটি, অ্যাপ্রুভাল বা হ্যান্ডওভার নিয়ে ভুল তথ্য দিতে চাই না — আমাদের এক্সিকিউটিভ আপনাকে সরাসরি নিশ্চিত করবেন।",
}

HANDOFF_REPLIES: dict[str, str] = {
    "en": "This needs a human executive, so I am handing your conversation over — someone will follow up with you directly.",
    "banglish": "Eta human executive er dorkar, tai apnar conversation ta handover kore dichchi — keu shorashori follow up korben.",
    "bn": "এটা হিউম্যান এক্সিকিউটিভের দরকার, তাই আপনার কথোপকথনটা হ্যান্ডওভার করে দিচ্ছি — কেউ সরাসরি ফলো আপ করবেন।",
}
