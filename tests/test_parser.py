# SPDX-License-Identifier: MIT
"""Tests for bangla_order_parser. All phone numbers are fictional samples."""

import json
import unittest

from bangla_order_parser import parse_order


class TestPhones(unittest.TestCase):
    def test_plain_mobile(self):
        result = parse_order("phone 01712345678")
        self.assertEqual(result["phone"]["value"], "01712345678")
        self.assertEqual(result["phone"]["international"], "+8801712345678")
        self.assertEqual(result["phone"]["operator_prefix"], "017")

    def test_bangla_digits_phone(self):
        result = parse_order("নম্বর ০১৮১২৩৪৫৬৭৮")
        self.assertEqual(result["phone"]["value"], "01812345678")

    def test_plus880_phone(self):
        result = parse_order("call +8801912345678")
        self.assertEqual(result["phone"]["value"], "01912345678")

    def test_880_without_plus_and_spaces(self):
        result = parse_order("880 16 1234 5678 e call diyen")
        self.assertEqual(result["phone"]["value"], "01612345678")

    def test_dashed_phone(self):
        result = parse_order("01712-345678")
        self.assertEqual(result["phone"]["value"], "01712345678")

    def test_invalid_operator_prefix_rejected(self):
        result = parse_order("phone 01212345678")
        self.assertIsNone(result["phone"])
        self.assertIn("phone", result["missing_fields"])

    def test_short_number_rejected(self):
        self.assertIsNone(parse_order("01712345")["phone"])


class TestNameQuantity(unittest.TestCase):
    def test_banglish_name(self):
        self.assertEqual(parse_order("amar nam Rahim Uddin, Mirpur")["name"]["value"],
                         "Rahim Uddin")

    def test_bangla_name(self):
        self.assertEqual(parse_order("আমার নাম করিম উদ্দিন, খুলনা")["name"]["value"],
                         "করিম উদ্দিন")

    def test_name_label(self):
        self.assertEqual(parse_order("Name: Fatema Begum, Uttara")["name"]["value"],
                         "Fatema Begum")

    def test_quantity_digit_ta(self):
        self.assertEqual(parse_order("2 ta shirt")["quantity"]["value"], 2)

    def test_quantity_bangla_digits(self):
        self.assertEqual(parse_order("২টা শার্ট")["quantity"]["value"], 2)

    def test_quantity_x_pattern(self):
        self.assertEqual(parse_order("lal panjabi x3")["quantity"]["value"], 3)

    def test_quantity_pcs(self):
        self.assertEqual(parse_order("5 pcs lagbe")["quantity"]["value"], 5)

    def test_quantity_banglish_words(self):
        self.assertEqual(parse_order("akta lal shirt")["quantity"]["value"], 1)
        self.assertEqual(parse_order("duita nil shirt")["quantity"]["value"], 2)
        self.assertEqual(parse_order("tinta kalo tshirt")["quantity"]["value"], 3)
        self.assertEqual(parse_order("pachti shada panjabi")["quantity"]["value"], 5)

    def test_quantity_bangla_words(self):
        self.assertEqual(parse_order("দুইটা নীল শার্ট")["quantity"]["value"], 2)
        self.assertEqual(parse_order("তিনটা কালো টি-শার্ট")["quantity"]["value"], 3)

    def test_quantity_english_word(self):
        self.assertEqual(parse_order("two pieces please")["quantity"]["value"], 2)


class TestAttributes(unittest.TestCase):
    def test_colours_banglish(self):
        values = [c["value"] for c in parse_order("lal ar nil shirt")["colours"]]
        self.assertEqual(values, ["red", "blue"])

    def test_colours_bangla(self):
        values = [c["value"] for c in parse_order("লাল আর সবুজ শাড়ি")["colours"]]
        self.assertEqual(values, ["red", "green"])

    def test_sky_blue_not_double_counted(self):
        values = [c["value"] for c in parse_order("akashi colour, sky blue o cholbe")["colours"]]
        self.assertEqual(values, ["sky_blue"])

    def test_size_label(self):
        self.assertEqual(parse_order("size XL")["sizes"][0]["value"], "XL")
        self.assertEqual(parse_order("সাইজ ৪২")["sizes"][0]["value"], "42")
        self.assertEqual(parse_order("M size lagbe")["sizes"][0]["value"], "M")

    def test_standalone_xl(self):
        self.assertEqual(parse_order("lal shirt XL")["sizes"][0]["value"], "XL")

    def test_payment_methods(self):
        self.assertEqual(parse_order("cod hobe")["payment_method"]["value"],
                         "cash_on_delivery")
        self.assertEqual(parse_order("ক্যাশ অন ডেলিভারি")["payment_method"]["value"],
                         "cash_on_delivery")
        self.assertEqual(parse_order("bkash e dibo")["payment_method"]["value"], "bkash")
        self.assertEqual(parse_order("বিকাশে পেমেন্ট করব")["payment_method"]["value"], "bkash")
        self.assertEqual(parse_order("nagad number din")["payment_method"]["value"], "nagad")
        self.assertEqual(parse_order("নগদে দিব")["payment_method"]["value"], "nagad")
        self.assertEqual(parse_order("bank transfer korbo")["payment_method"]["value"],
                         "bank_transfer")

    def test_delivery_zone_inside(self):
        self.assertEqual(parse_order("dhakar bhitore delivery")["delivery_zone"]["value"],
                         "inside_dhaka")
        self.assertEqual(parse_order("ঢাকার ভিতরে")["delivery_zone"]["value"], "inside_dhaka")

    def test_delivery_zone_outside(self):
        self.assertEqual(parse_order("dhakar bahire pathaben")["delivery_zone"]["value"],
                         "outside_dhaka")
        self.assertEqual(parse_order("ঢাকার বাইরে, সিলেট")["delivery_zone"]["value"],
                         "outside_dhaka")

    def test_areas(self):
        values = [a["value"] for a in parse_order("Mirpur theke Uttara")["areas"]]
        self.assertEqual(values, ["Mirpur", "Uttara"])
        self.assertEqual(parse_order("চট্টগ্রামে পাঠাবেন")["areas"][0]["value"], "Chattogram")
        self.assertEqual(parse_order("Cox's Bazar")["areas"][0]["value"], "Cox's Bazar")

    def test_amounts(self):
        self.assertEqual(parse_order("dam 850 tk")["amounts_bdt"][0]["value_bdt"], 850)
        self.assertEqual(parse_order("৳১,২০০")["amounts_bdt"][0]["value_bdt"], 1200)
        self.assertEqual(parse_order("1200 টাকা")["amounts_bdt"][0]["value_bdt"], 1200)

    def test_address_label(self):
        result = parse_order("thikana: House 5, Road 2, Mirpur, phone 01712345678")
        self.assertIn("House 5", result["address_hint"]["value"])
        self.assertNotIn("01712345678", result["address_hint"]["value"])

    def test_address_parts(self):
        result = parse_order("house 5 road 2 block C")
        self.assertIn("road 2", result["address_hint"]["value"].lower())

    def test_urgency(self):
        self.assertTrue(parse_order("urgent lagbe, ajkei")["urgency"]["is_urgent"])
        self.assertTrue(parse_order("তাড়াতাড়ি পাঠাবেন")["urgency"]["is_urgent"])
        self.assertFalse(parse_order("kalke dileo hobe")["urgency"]["is_urgent"])


class TestCompleteness(unittest.TestCase):
    FULL = ("amar nam Rahim Uddin, 2 ta lal shirt size XL, Mirpur, "
            "house 5 road 2, cod, phone 01712345678")

    def test_full_order_scores_100(self):
        result = parse_order(self.FULL)
        self.assertEqual(result["completeness_score"], 100)
        self.assertEqual(result["missing_fields"], [])
        self.assertEqual(result["next_questions"]["banglish"], [])

    def test_missing_fields_and_questions(self):
        result = parse_order("lal shirt lagbe")
        self.assertIn("phone", result["missing_fields"])
        self.assertIn("name", result["missing_fields"])
        self.assertNotIn("colour_or_size", result["missing_fields"])
        self.assertEqual(len(result["next_questions"]["banglish"]),
                         len(result["missing_fields"]))
        self.assertEqual(len(result["next_questions"]["bangla"]),
                         len(result["missing_fields"]))

    def test_colour_or_size_missing_only_when_neither(self):
        self.assertIn("colour_or_size", parse_order("2 ta shirt")["missing_fields"])
        self.assertNotIn("colour_or_size", parse_order("2 ta shirt size L")["missing_fields"])

    def test_empty_input_does_not_crash(self):
        result = parse_order("")
        self.assertEqual(result["completeness_score"], 0)
        self.assertEqual(len(result["missing_fields"]), 6)

    def test_gibberish_does_not_crash_and_is_json(self):
        result = parse_order("asdf qwer !!! 123")
        json.dumps(result)  # must be JSON-serializable
        self.assertIsNone(result["phone"])

    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            parse_order(None)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
