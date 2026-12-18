# GeoTech fraud case study

A review of 21 fictional transactions across three accounts in September 2020. The investigation asks which purchases were likely unauthorized, how to use 300 daily reviews, and how an AI assistant should check its claims before recommending action.

[Read the three-page report](reports/GeoTech-case-study.pdf)

| Part | Findings | Reproduce the analysis |
|---|---|---|
| 1. Fraud investigation | [Evidence and 21 verdicts](reports/01_fraud_investigation.md) | [Notebook](notebooks/01_fraud_investigation.ipynb) · [SQLite query](sql/shared_devices.sql) |
| 2. Detection rules | [Rule comparison and device signal](reports/02_detection_rules.md) | [Notebook](notebooks/02_detection_rules.ipynb) · [Python signal](src/detection_rules.py) |
| 3. AI agent design | [Investigation flow, tools, prompt and tests](reports/03_ai_agent_design.md) | Design only. No API key required. |

## Findings

- One device switched from Lan to Thao and back in 14 minutes. Only Lan's #20 was specifically disputed. The verdicts are analyst judgments and can change with new evidence.
- Rule B covers 90 confirmed cases in 250 reviews. Random selection from Rule A covers about 30 in 300 reviews. A ranked queue could change that comparison.
- The draft agent summary used the wrong IP and local time. The proposed checks compare each claim with the original record.

## Run the Python analysis

Use Python 3.10 or later from the project root. The script and tests use only the standard library.

```powershell
python -m src.fraud_case_study
python -m unittest discover -s tests -v
```

To try a new transaction, add a row to a copy of [transactions.csv](data/transactions.csv) with the same headers and a unique ID. Pass the path to that copy in place of the example path below.

```powershell
python -m src.fraud_case_study --transactions data/transactions.csv
```

The script checks data quality, computes travel metrics, runs the shared-device query in SQLite and flags rapid account switches. It does not assign verdicts automatically.

## Run the notebooks

In your Python environment, install the notebook dependencies and open JupyterLab.

```powershell
python -m pip install -r requirements.txt
python -m jupyterlab
```

Open either notebook and select **Run All**. In VS Code, select the same Python environment as the notebook kernel. Both notebooks run independently. Part 1 joins the handwritten assessments in its Markdown report to transaction IDs. When adding a transaction, add its assessment to the appendix before rerunning that join. Part 2 uses daily figures from the assignment for the rule comparison and the 21 transactions for the device replay.

## Assumptions

- Offset-free timestamps use Vietnam time (GMT+7). Explicit offsets are converted to Vietnam time.
- Invalid coordinates prevent distance calculations on both adjacent legs. An invalid IP does not affect GPS calculations.
- A valid IP alone cannot establish a country, VPN use or who authorized a purchase.
- The 60-minute cutoff is a trial setting. The shared-device SQL query uses the full history, while alerts use only previous events on the same device.
