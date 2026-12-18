# Part 2 — Which alerts should analysts review?

**Start with B.** Analysts have 300 slots for 50,000 purchases and about 200 confirmed frauds daily. Assume random selection when alerts exceed capacity.

| Rule | Flags | Confirmed | Precision | Full recall | Reviewed | Expected cases | Recall after review |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 1,500 | 150 | 10% | 75% | 300 | 30 | 15% |
| B | 250 | 90 | 36% | 45% | 250 | 90 | 45% |

B leaves 50 slots for urgent cases. A’s top 300 would need over 30% precision to beat B on count. Compare preventable losses after review costs, declined purchases and lost customers. One #20 equals 480 charges like #17. A could save more even with fewer cases. Check overlap before combining queues.

**Reporting bias.** B requires spending above three times the customer’s average. Customers may notice large losses more often than small tests. That can skew measured precision in B’s favor if A catches more unreported tests. Audit samples from both queues and unflagged purchases after equal reporting periods.

**New signal.** `flag_shared_device` flags consecutive purchases on one device by different customers less than 60 minutes apart. It caught #8 after 6 minutes and #20 after 8. Test this cutoff before deployment. Group family tablet alerts for review. Rotating device IDs can evade the check.
