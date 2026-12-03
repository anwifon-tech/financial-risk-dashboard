# Financial Risk Dashboard

A data analytics and financial engineering project that measures the risk behind the returns of three large technology stocks: Apple (AAPL), Microsoft (MSFT) and NVIDIA (NVDA). It covers five years of daily prices (December 2021 to December 2026) and turns them into documented risk metrics and an interactive dashboard.

> Educational project using historical data. It is not investment advice, and past performance does not predict future results.

## Dashboard

![Portfolio overview](dashboard/page1_overview.png)
![Risk analysis](dashboard/page2_risk_analysis.png)

A PDF copy is in [`dashboard/Dashboard.pdf`](dashboard/Dashboard.pdf).

## Key findings

| Asset | Annual return | Volatility | Sharpe | Sortino | Max drawdown | 1-day VaR 95% | 1-day VaR 99% |
|---|---|---|---|---|---|---|---|
| Portfolio (equal weight) | 23.94% | 30.54% | 0.69 | 1.03 | -41.69% | 2.93% | 4.80% |
| NVDA | 37.65% | 54.05% | 0.64 | 1.00 | -65.35% | 5.02% | 7.73% |
| AAPL | 17.15% | 28.09% | 0.50 | 0.74 | -33.36% | 2.71% | 4.81% |
| MSFT | 8.55% | 28.51% | 0.19 | 0.29 | -37.04% | 2.71% | 4.21% |

- NVDA delivered the highest return but also the deepest fall (-65%) and the widest daily risk.
- The equal-weight portfolio had a higher Sharpe ratio than NVDA alone (0.69 vs 0.64) and a shallower worst drawdown (-42% vs -65%).
- Daily returns of the three stocks are only moderately correlated (0.45 to 0.54), which is where the diversification benefit comes from.
- NVDA's rolling volatility spikes above 100% at the end of the data. This reflects real market moves in November 2026, including a one-day gain of about 31% on 23 November 2026, and is not a data error.

## How it works

```
Yahoo Finance (yfinance) -> Python (pandas, NumPy) -> Google BigQuery -> Looker Studio
```

1. `download_data.py` downloads five years of adjusted prices (open, high, low, close).
2. `clean_data.py` removes incomplete and duplicate rows and runs validation checks.
3. `upload_to_bigquery.py` loads the clean data into the `stock_prices` table.
4. `calculate_risk.py` builds the daily risk series (`risk_daily` table).
5. `calculate_summary.py` builds the summary metrics (`risk_summary`) and correlations (`correlations`).
6. Looker Studio reads the three result tables to draw the dashboard.

## Metric definitions

| Metric | Calculation | Interpretation |
|---|---|---|
| Daily return | `P(t) / P(t-1) - 1` | Percentage change from the previous day |
| Cumulative return | product of `(1 + daily return)` minus 1 | Total gain or loss since the start |
| Annualised return | `(1 + total return)^(252 / days) - 1` | Average yearly growth rate |
| Annualised volatility | `std(daily returns) x sqrt(252)` | Typical size of yearly price swings |
| Rolling 30-day volatility | `std(last 30 daily returns) x sqrt(252)` | How risky the recent period has been |
| Sharpe ratio | `(annual return - risk-free rate) / annual volatility` | Return earned per unit of total risk |
| Sortino ratio | `(annual return - risk-free rate) / downside deviation` | Like Sharpe, but only penalises falls |
| Drawdown | `value / highest value so far - 1` | How far below its previous peak |
| Maximum drawdown | minimum of the drawdown series | Worst peak-to-trough fall |
| VaR 95% / 99% (1 day) | minus the 5th / 1st percentile of daily returns | Loss exceeded on only 1 day in 20 / 100 (historical method) |
| Correlation | Pearson correlation of daily returns | 1 = move together, 0 = unrelated |

## Assumptions and limitations

- The portfolio is equal-weight (one third each) and rebalanced daily.
- The risk-free rate is a placeholder of 3% per year.
- VaR is historical (no distribution assumed) and covers one day only.
- Prices are adjusted for splits and dividends (`auto_adjust=True`).
- Dashboard charts group daily data by month for readability, so each point is a monthly average.
- Data validation removed one empty NVDA row (2021-12-01) from the raw download. After cleaning, each stock has 1,254 rows with identical dates.

## Reproduce it

Requirements: Python 3.10+, a Google Cloud project with BigQuery, and the Google Cloud CLI.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
gcloud auth application-default login
gcloud config set project YOUR-PROJECT-ID
```

Create a BigQuery dataset and a `stock_prices` table with the columns `Date, Ticker, Close_Price, Open_Price, High_Price, Low_Price`, then set the project and dataset names at the top of each script and run them in order:

```powershell
python src\download_data.py
python src\clean_data.py
python src\upload_to_bigquery.py
python src\calculate_risk.py
python src\calculate_summary.py
```

Notes:

- The dataset is named `finacial_risk` (sic). The spelling is kept throughout the code.
- The project used BigQuery sandbox mode, where tables expire after 60 days. `fix_dataset.py` resets the expiration to a sandbox-compatible value. The tables can be rebuilt at any time by re-running the scripts.
- No credentials are stored in this repository. Authentication uses Application Default Credentials.

## Tech stack

Python, pandas, NumPy, yfinance, Google BigQuery (SQL), Looker Studio, VS Code, Git and GitHub.

## Author

Anwi Jennifer · [LinkedIn](https://www.linkedin.com/in/anwi-jennifer-a8044532b)