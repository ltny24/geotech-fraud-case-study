# Part 3 — Review of the investigation agent

### 1. What I accept and reject

1. **Likely fraud, yes. 98%, no.** Lan’s dispute and the Steam sequence support the verdict. No calibration supports that number.
2. **Washington fits the coordinates.** They don’t establish Lan’s presence. The local hour is wrong and her normal shopping hours are unknown.
3. **The device was already known.** Thao used it at #2 and #8. It also appears on Lan’s #17–19.
4. **Wrong IP and unsupported VPN claim.** #20 used `156.33.242.12`. The cited `.9` belongs to #8. No reputation result was supplied.
5. **No chargeback history was provided.** A dispute doesn’t establish prior chargebacks.
6. **Reject closure and blocking.** Preserve the records and send the disputed sequence to an analyst.

### 2. Investigation flow

```text
Dispute → fetch records → validate fields → check devices and IPs → compute times
    → draft cited findings → verify claims and policy
        ├─ missing evidence, conflicts or proposed restriction → analyst
        └─ supported findings → return assessment
```

### 3. Tools

| Tool | Input | Returns | Error caught |
|---|---|---|---|
| get_case | Case ID | Purchases, dispute, profile and source IDs | Missing Steam charges |
| validate | Transaction ID | Field errors and recorded time zone | Misread local time |
| device_history | Device, cutoff | Prior accounts and events | “New” device |
| network_lookup | IP, time | Dated VPN estimate or unknown | Unverified VPN |
| time_and_travel | Events, target zone | Local time, km, hours and km/h | Wrong DC hour |

The agent read 20:50 Vietnam time as 8:50 PM in Washington. On September 19 that was **09:50 EDT**. A calculation tool applies daylight saving rules, checks coordinate order and units, and returns inputs an analyst can reproduce. VPN estimates depend on external records and can go stale.

### 4. Check each claim

Log sources and outcomes on both paths. Enforce the three allowed actions as a JSON enum. Match every citation to its transaction and field. Recompute times and distances. For #20, reject the wrong hour, IP and device history, flag unsupported claims about confidence, habits, VPN and chargebacks, and reject prohibited actions. Even a matching citation can point to stale or spoofed data.

### 5. System prompt

Use only approved tool results. Cite each fact. Call tools for arithmetic and time conversions. Never invent history, infer intent or present a report as proof. Base confidence on source quality and alternative explanations. Never block a device, close an account or change records.

Return JSON with `verdict` (fraud, legit, needs_human), `confidence` (low, medium, high), `evidence` (list of claim, tool and evidence_id), `limitations` and `recommended_action`. For unresolved disputes, linked accounts, unreliable evidence, low confidence or adverse actions, return needs_human and escalate_to_analyst. Otherwise choose request_customer_confirmation or no_action. Use only these three actions.

### 6. Tests and measures

Replay #20 and require the correct IP, local time and analyst referral. Conflicting GPS and IP with no corroboration should return needs_human. An undisputed routine home purchase on a familiar device should return legit. Measure the **share of verified claims** and **fraud recall at 300 reviews** on independently checked cases.

### AI use

AI helped draft code and edit the report. I disagreed with its “can’t tell” assessments for #17–19 and #8. The rapid account switches around Lan’s disputed purchase made card testing more likely to me.
