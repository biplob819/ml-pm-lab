# Architecture

Draft for the class to review and correct. It shows what runs, what each script reads and writes, and where the product decisions in `decisions/product.toml` enter. Every script in `src/` appears in at least one diagram (a test checks this).

## Tech architecture

What runs where. All of it is local Python. The only network call is `download.py`, which fetches the public dataset once. Raw data and models stay out of git.

```mermaid
flowchart TD
  UCI[("UCI Online Retail II<br/>public, CC BY 4.0")] -->|"one download, cached"| download["download.py"]
  download --> raw[("data/raw/retail.csv<br/>git-ignored")]
  subgraph stage1["1. Understand the data"]
    profile_data["profile_data.py"]
    labels["labels.py"]
  end
  subgraph stage2["2. Build the tables"]
    features["features.py"] --> tables[("data/processed/<br/>train.csv, test.csv")]
  end
  subgraph stage3["3. Train and test"]
    leakage_demo["leakage_demo.py"]
    churn["churn.py"]
    revenue["revenue.py"]
  end
  subgraph stage4["4. Act and watch"]
    call_list["call_list.py"]
    monitor["monitor.py"]
  end
  raw --> stage1 --> stage2 --> stage3 --> stage4
  stage3 --> models[("models/*.joblib<br/>git-ignored")] --> monitor
  stage1 & stage3 & stage4 --> reports[("reports/<br/>JSON, CSV, PNG")]
  toml[["decisions/product.toml<br/>D0-D7, set by the class"]] -.->|"config.decision()"| stage2 & stage3 & stage4
  harness["harness/<br/>decide · node_start · node_converge"] -->|"decide.py writes"| toml
  harness -->|"gates: lint + acceptance tests"| reports
```

## Data flow

The pipeline from raw rows to the 200 calls and the finance forecast. Yellow boxes are the class's decisions, entered where the code reads them.

```mermaid
flowchart TD
  raw[("Raw transactions<br/>1,044,848 rows")] --> download["download.py<br/>keep each invoice once"]
  download --> profile_data["profile_data.py<br/>profile.json"]
  profile_data --> D1{{"D1: drop rows<br/>with no customer ID"}}:::dec
  D1 --> clean["data.clean()<br/>customer, revenue, cancellations"]
  clean --> labels["labels.py<br/>churn share at 30/60/90/180 days"]
  labels --> D2{{"D2: churn = no purchase<br/>in 90 days"}}:::dec
  D2 --> features["features.py<br/>10 features before each cut-off,<br/>train Mar-Nov 2010, test 1 Mar 2011"]
  features --> leakage_demo["leakage_demo.py<br/>whole-file order count: 0.75 to 0.90"]
  leakage_demo --> D3{{"D3: reject the<br/>leaky feature"}}:::dec
  D3 --> churn["churn.py<br/>classifier vs recency score and 60-day rule"]
  D3 --> revenue["revenue.py<br/>regressor vs repeat-last-90-days"]
  churn --> D4{{"D4: precision at 200"}}:::dec
  D4 --> call_list["call_list.py<br/>three rankings of the top 200"]
  D0{{"D0: 200 calls a month"}}:::dec --> call_list
  call_list --> D5{{"D5: revenue at risk<br/>p(churn) x recent revenue"}}:::dec
  D5 --> calls[["reports/call_list.csv<br/>200 accounts for Customer Success"]]
  revenue --> D6{{"D6: error on the total,<br/>pass mark 15%"}}:::dec
  D6 --> forecast[["reports/finance_forecast.json<br/>source: repeat-last-90-days"]]
  calls --> monitor["monitor.py<br/>replay Apr-Sep 2011, no retraining"]
  forecast --> monitor
  monitor --> D7{{"D7: keep churn model; finance on baseline;<br/>retrain revenue until inside 15%"}}:::dec
  classDef dec fill:#fde68a,stroke:#b45309,color:#111
```
