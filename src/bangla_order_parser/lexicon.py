# SPDX-License-Identifier: MIT
"""Lexicons for Bangla / Banglish / English order parsing.

All mappings are deliberately explicit and auditable. Canonical values are
English slugs; aliases cover Bangla script, Banglish (Roman Bangla) and
English spellings commonly typed in Facebook-commerce messages in Bangladesh.
"""

from __future__ import annotations

BANGLA_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

# canonical colour -> aliases (longest aliases are matched first by the parser)
COLOURS: dict[str, tuple[str, ...]] = {
    "red": ("lal", "red", "লাল"),
    "blue": ("nil", "neel", "blue", "নীল"),
    "black": ("kalo", "black", "কালো"),
    "white": ("shada", "sada", "white", "সাদা"),
    "yellow": ("holud", "yellow", "হলুদ"),
    "green": ("shobuj", "sobuj", "green", "সবুজ"),
    "pink": ("golapi", "pink", "গোলাপি"),
    "purple": ("beguni", "purple", "বেগুনি"),
    "orange": ("komola", "orange", "কমলা"),
    "grey": ("dhusor", "grey", "gray", "ধূসর"),
    "brown": ("khayeri", "khoyeri", "brown", "খয়েরি"),
    "golden": ("sonali", "golden", "gold", "সোনালি"),
    "silver": ("rupali", "silver", "রুপালি"),
    "sky_blue": ("akashi", "sky blue", "আকাশি"),
    "magenta": ("jam", "magenta", "জাম"),
    "maroon": ("merun", "maroon", "মেরুন"),
    "olive": ("jolpai", "olive", "জলপাই"),
    "cream": ("cream", "ক্রিম"),
    "navy": ("navy blue", "navy", "নেভি"),
    "teal": ("teal", "টিল"),
}

# quantity word -> value. Includes counted forms (ekta = "one piece/item").
QUANTITY_WORDS: dict[str, int] = {
    # Banglish counted + bare
    "ekta": 1, "akta": 1, "ekti": 1, "akti": 1, "ek": 1,
    "duita": 2, "duiti": 2, "dui": 2,
    "tinta": 3, "tinti": 3, "tin": 3,
    "charta": 4, "charti": 4, "char": 4,
    "pachta": 5, "pachti": 5, "pach": 5, "panch": 5, "pancta": 5,
    "choyta": 6, "choyti": 6, "choy": 6,
    "shatta": 7, "shatti": 7, "shat": 7,
    "atta": 8, "atti": 8, "at": 8,
    "noyta": 9, "noyti": 9, "noy": 9,
    "doshta": 10, "doshti": 10, "dosh": 10,
    # Bangla script
    "একটা": 1, "একটি": 1, "এক": 1,
    "দুইটা": 2, "দুটি": 2, "দুই": 2,
    "তিনটা": 3, "তিনটি": 3, "তিন": 3,
    "চারটা": 4, "চারটি": 4, "চার": 4,
    "পাঁচটা": 5, "পাঁচটি": 5, "পাঁচ": 5,
    "ছয়টা": 6, "ছয়টি": 6, "ছয়": 6,
    "সাতটা": 7, "সাতটি": 7, "সাত": 7,
    "আটটা": 8, "আটটি": 8, "আট": 8,
    "নয়টা": 9, "নয়টি": 9, "নয়": 9,
    "দশটা": 10, "দশটি": 10, "দশ": 10,
    # English
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

# Bare number words that are too ambiguous alone ("at", "ek", "one") only
# count when followed by a counted noun / colour / size context; the parser
# handles counted forms and explicit patterns first.
AMBIGUOUS_QUANTITY_WORDS = {"at", "ek", "এক", "one", "char", "চার"}

PAYMENT_METHODS: dict[str, tuple[str, ...]] = {
    "cash_on_delivery": (
        "cash on delivery", "ক্যাশ অন ডেলিভারি", "cod", "ক্যাশ",
        "cash", "হাতে পেয়ে টাকা", "hate peye taka",
    ),
    "bkash": ("bkash", "bikash", "বিকাশ"),
    "nagad": ("nagad", "নগদ"),
    "rocket": ("rocket", "রকেট"),
    "bank_transfer": ("bank transfer", "bank e transfer", "ব্যাংক ট্রান্সফার", "ব্যাংকে"),
    "card": ("card payment", "card e", "card", "কার্ড"),
}

INSIDE_DHAKA = (
    "dhakar bhitor", "dhakar bhitore", "dhakar vitore", "dhakar vitor",
    "ঢাকার ভিতরে", "ঢাকার ভেতরে", "inside dhaka", "dhaka inside",
)
OUTSIDE_DHAKA = (
    "dhakar bahire", "dhakar baire", "dhakar bahir", "dhakar bair",
    "ঢাকার বাইরে", "outside dhaka", "dhaka outside",
)

# canonical area -> aliases (Dhaka areas + major districts/cities)
AREAS: dict[str, tuple[str, ...]] = {
    "Mirpur": ("mirpur", "মিরপুর"),
    "Uttara": ("uttara", "উত্তরা"),
    "Dhanmondi": ("dhanmondi", "ধানমন্ডি"),
    "Gulshan": ("gulshan", "গুলশান"),
    "Banani": ("banani", "বনানী"),
    "Mohammadpur": ("mohammadpur", "মোহাম্মদপুর"),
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
    "Barishal": ("barishal", "barisal", "বরিশাল"),
    "Rangpur": ("rangpur", "রংপুর"),
    "Cumilla": ("cumilla", "comilla", "কুমিল্লা"),
    "Mymensingh": ("mymensingh", "ময়মনসিংহ"),
    "Cox's Bazar": ("cox's bazar", "coxs bazar", "cox bazar", "কক্সবাজার"),
    "Dhaka": ("dhaka", "ঢাকা"),
}

URGENCY_MARKERS: dict[str, tuple[str, ...]] = {
    "urgent": ("urgent", "joruri", "জরুরি", "জরুরী"),
    "quickly": ("taratarai", "taratari", "তাড়াতাড়ি", "as soon as possible", "asap"),
    "today": ("ajkei", "ajke", "আজকেই", "আজকে", "today"),
    "tomorrow": ("kalkei", "kalke", "কালকেই", "কালকে", "tomorrow"),
}

# Questions asked only for missing fields. Banglish first, Bangla script second.
NEXT_QUESTIONS: dict[str, tuple[str, str]] = {
    "name": (
        "Apnar nam ta bolben please?",
        "আপনার নামটা বলবেন প্লিজ?",
    ),
    "phone": (
        "Delivery-r jonno apnar mobile number ta din please (01 diye shuru 11 digit).",
        "ডেলিভারির জন্য আপনার মোবাইল নম্বরটা দিন প্লিজ (01 দিয়ে শুরু ১১ ডিজিট)।",
    ),
    "quantity": (
        "Koita lagbe apnar?",
        "কয়টা লাগবে আপনার?",
    ),
    "colour_or_size": (
        "Kon colour / size ta lagbe bolben please?",
        "কোন কালার / সাইজটা লাগবে বলবেন প্লিজ?",
    ),
    "address": (
        "Delivery address ta din please (house/road/area shoho).",
        "ডেলিভারির ঠিকানাটা দিন প্লিজ (বাসা/রোড/এলাকাসহ)।",
    ),
    "payment_method": (
        "Payment kivabe korben — cash on delivery, bKash, naki Nagad?",
        "পেমেন্ট কীভাবে করবেন — ক্যাশ অন ডেলিভারি, বিকাশ, নাকি নগদ?",
    ),
}

# Completeness weights; they sum to 100.
COMPLETENESS_WEIGHTS: dict[str, int] = {
    "name": 15,
    "phone": 30,
    "quantity": 15,
    "colour_or_size": 15,
    "address": 15,
    "payment_method": 10,
}
