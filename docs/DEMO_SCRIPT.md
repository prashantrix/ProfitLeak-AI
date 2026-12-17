# Three minutes with ProfitLeak AI

Use [Quick start](../README.md#quick-start) with `PROFITLEAK_PUBLIC=1`, no API key
and the default settings. Start on **Settlement review** with the sidebar open.
The cues below use the first **Finding ID** for each rule in the bundled demo.
Keep **Sort by** on **Finding ID** and **Evidence state** on **All states**.

| Time | On screen | Say |
| --- | --- | --- |
| 0:00–0:20 | Point to **Public demo, synthetic data only** and **Demo dataset (SYNTHETIC)**. Click **Run reconciliation**. | “A bank deposit can balance even when an item fee is wrong. Let’s check 1,400 fictional order items and see which ones deserve a closer look.” |
| 0:20–0:43 | Show **Potential overcharges**, **Unpaid exposure** and **Candidate findings**. | “We have 35 candidates. Fee differences of ₹143.32 and excess return deductions of ₹160.00 make ₹303.32 in potential overcharges. Another ₹27,056.77 is pending review. A later payout could still arrive.” |
| 0:43–1:05 | Expand **Run controls**, point to **Payouts** and **Bank credits, net**, then collapse. | “Both sides total ₹2,949,560.23. Here we can check which rows were used, duplicated or quarantined. A balanced payout tells us how much moved. Now let’s check individual charges.” |
| 1:05–1:35 | Set **Rule** to **REC-002**. In **Evidence for finding**, show `REC-002:I000036:COMMISSION_FEE`. Expand **Key fields · full source rows**. | “Order row 37 shows ₹264.56. Rate card row 4 sets commission at 7.50 percent, which rounds to ₹19.84. Settlement row 106 debits ₹25.30. The difference is ₹5.46, above the ₹1.00 tolerance.” |
| 1:35–2:05 | Switch to **REC-006** and `REC-006:I000064:R000064A`. Point to settlement rows 192–194. | “The refund links this return to the item. Two distinct deductions of ₹20.00 share that return ID. That’s ₹40.00 against an allowance of ₹20.00. The excess is ₹20.00. Repeated copies of the same export row count only once.” |
| 2:05–2:35 | Choose **REC-001** and `REC-001:I000265`. Show **Q · Absence query · end date excluded** and order row 266. | “This item was due September 3. The search for a sale from August 1 up to, but excluding, November 1 found zero matches. The expected net is ₹2,973.92. Actual and delta remain unknown. I’d look for a later credit in the seller portal.” |
| 2:35–3:00 | Scroll to **Explanation**, **Rule-based**, **What to check next** and **What this does not prove**. | “The evidence is available offline. Optional AI can prioritize review checks. The engine owns the figures. These are synthetic candidates for human review. No dispute was sent, and no recovery has been established.” |

The timed script uses the D08 public-mode AppTest run. See [verification](evidence/D08.md).
The export work on the separate D07 branch is outside this recording.
