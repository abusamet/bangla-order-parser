# Reply Templates — Bangla + Banglish

Ready-to-send templates keyed to the parser's `missing_fields`. Replace the
bracketed parts; never add a price, stock claim, or delivery date that a
human admin has not confirmed.

## Missing phone

- Banglish: "Dhonnobad! Delivery-r jonno apnar mobile number ta din please (01 diye shuru 11 digit)."
- Bangla: "ধন্যবাদ! ডেলিভারির জন্য আপনার মোবাইল নম্বরটা দিন প্লিজ (01 দিয়ে শুরু ১১ ডিজিট)।"

## Missing name

- Banglish: "Apnar nam ta bolben please? Parcel e nam ta lagbe."
- Bangla: "আপনার নামটা বলবেন প্লিজ? পার্সেলে নামটা লাগবে।"

## Missing quantity

- Banglish: "Koita lagbe apnar — ekta, naki beshi?"
- Bangla: "কয়টা লাগবে আপনার — একটা, নাকি বেশি?"

## Missing colour / size

- Banglish: "Kon colour / size ta lagbe bolben please?"
- Bangla: "কোন কালার / সাইজটা লাগবে বলবেন প্লিজ?"

## Missing address

- Banglish: "Delivery address ta din please (house/road/area shoho), ar dhakar bhitore naki bahire bolben."
- Bangla: "ডেলিভারির ঠিকানাটা দিন প্লিজ (বাসা/রোড/এলাকাসহ), আর ঢাকার ভিতরে নাকি বাইরে বলবেন।"

## Missing payment method

- Banglish: "Payment kivabe korben — cash on delivery, bKash, naki Nagad?"
- Bangla: "পেমেন্ট কীভাবে করবেন — ক্যাশ অন ডেলিভারি, বিকাশ, নাকি নগদ?"

## Confirmation summary (send before human confirmation)

Banglish:

```text
Apnar order ta sajiye dilam, dekhe nin please:
Nam: [name]
Phone: [phone]
Poriman: [quantity] ta, Colour/Size: [colour] / [size]
Thikana: [address], [area]
Payment: [payment_method]
Shob thik thakle "confirm" likhun, amader admin price ar delivery charge
janiye final confirm korben.
```

Bangla:

```text
আপনার অর্ডারটা সাজিয়ে দিলাম, দেখে নিন প্লিজ:
নাম: [name]
ফোন: [phone]
পরিমাণ: [quantity]টা, কালার/সাইজ: [colour] / [size]
ঠিকানা: [address], [area]
পেমেন্ট: [payment_method]
সব ঠিক থাকলে "কনফার্ম" লিখুন, আমাদের অ্যাডমিন দাম আর ডেলিভারি চার্জ
জানিয়ে ফাইনাল কনফার্ম করবেন।
```
