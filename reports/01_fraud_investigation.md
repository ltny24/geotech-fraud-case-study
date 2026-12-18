# Part 1 — Who authorized the purchases?

**Prioritize Lan’s #20 and Thao’s #8.** Lan disputed the VND 4.8m Apple purchase. Thao reported several purchases without naming them. I’d open Lan’s dispute now, confirm the three Steam charges with her and ask Thao about #8. The [appendix](#transaction-verdicts) covers all 21 transactions.

**Strong link.** On September 19, Lan’s three small Steam charges look like card testing. After #19 at 20:36, device `A8:20:66:58:8D:41` switched to Thao (#8 at 20:42), then back to Lan (#20 at 20:50). That’s **14 minutes from #19 to #20**. Neither normally uses this device.

**Moderate location evidence.** Nine of Thao’s ten purchases used devices other than her usual one. In Washington, #3, #5 and #8 fall within 167 m of each other across three devices. Lan’s #17–20 are about 12 m from #8. A common location feed or spoofed coordinates could explain the cluster. I’d check login records before attributing #3 or #5 to the same person.

**Weak network evidence.** Thao’s #2, #5, #8, #10 and Lan’s #17–20 share `156.33.0.0/16`. The broad range alone carries less weight than the exact IP match between Thao’s #4 and Minh’s #15, itself weak two days apart. I found no direct Lan–Minh link.

**Minh’s freeze was likely excessive.** His IP changed from `113.161.12.40` (#11, #14) to `173.166.164.121` (#15). His usual device and home-city coordinates stayed the same. Given his work VPN, I’d ask him to confirm #15 before freezing the card. This could be a Rule A false positive, but we lack IP countries and the bank’s actual trigger.

**Travel and data quality.** Speed alone cannot tell which of two purchases was unauthorized. I used Vietnam time (GMT+7), skipped distances into and out of #7 and excluded only #9’s IP from network comparisons.

## Appendix A

### Transaction verdicts

Thao #1–10 · Minh #11–15 · Lan #16–21. Fraud means likely unauthorized after review. Confidence rates support for the verdict. For “Can't tell”, medium means competing explanations remain plausible, low means the data itself is too limited to compare them. The last column gives the next check for unresolved cases.

| # | Verdict | Confidence | Evidence and next check |
|---:|---|---|---|
| 1 | Legit | High | Usual device in Ho Chi Minh City. Thao didn’t single out this purchase. |
| 2 | Can't tell | Medium | The device later links to Lan, but two weeks separate the events. Ask Thao about Apple. |
| 3 | Can't tell | Medium | #2 to #3 implies 1,524 km/h. #5 is 75 m away and #8 is 105 m away, but neither shares this device. Check which session produced the coordinates. |
| 4 | Can't tell | Medium | Four days allow travel. The IP also appears on Minh’s #15. Ask about the Nike purchase and device. |
| 5 | Can't tell | Medium | Only 167 m from #8, on a different device four days earlier. The shared IP prefix and location could reflect common infrastructure. Verify the Amazon order. |
| 6 | Can't tell | Low | Valid South Pacific coordinates are surprising. Check the GPS source and whether Thao recognizes the device. |
| 7 | Can't tell | Low | Latitude −92.253425° is impossible. Check the original location record and Chanel receipt. |
| 8 | Fraud | Medium | Thao’s Lazada purchase falls between two Lan purchases on the same device. Confirm #8 with Thao. |
| 9 | Can't tell | Medium | Only 88 m from #1, but an unfamiliar UUID and 1,091 km/h from #8 warrant review. The IP 156.33.341.9 may be a typo. Verify the raw log before assigning any network. |
| 10 | Can't tell | Medium | Device from #3 returns after 19 days. The shared network prefix adds little. Ask Thao about the Google charge. |
| 11 | Legit | High | Minh’s usual device and home city. |
| 12 | Legit | High | Singapore location and Changi Duty Free fit a work trip on his usual device. |
| 13 | Legit | High | Same device and IP. Over ten hours allow a flight from Singapore to Tokyo. |
| 14 | Legit | High | Back in Ho Chi Minh City after five days on his usual device. |
| 15 | Legit | Medium-high | Same coordinates and device as #14. The IP change alone is weak evidence. |
| 16 | Legit | High | Lan’s usual device in Hanoi. |
| 17 | Fraud | Medium | In hindsight, a VND 10,000 Steam charge starts a possible card test on the device used for #20. |
| 18 | Fraud | Medium | Same amount, IP and device two minutes later. The later switch makes testing more plausible. |
| 19 | Fraud | Medium-high | The third Steam charge in five minutes doubles to VND 20,000. The device switches to Thao and back to Lan within 14 minutes. |
| 20 | Fraud | Medium-high | Lan disputed the VND 4.8m Apple purchase after the Steam charges. The device also appears on Thao’s account. |
| 21 | Legit | High | Lan’s usual device returns in Hanoi. The implied 1,169 km/h flags the pair. Lan specifically disputed #20. |
