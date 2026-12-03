# The RBI Ripple Effect

**An undergraduate financial economics and applied statistics project | 2020–2025**

[Launch the interactive dashboard](https://rbi-ripple-effect-hh6rudp2cyuhiqzfpjla9p.streamlit.app/)

## Research question
Do selected Indian banking stocks exhibit benchmark-adjusted returns around RBI policy announcements, and do public and private banks react differently?

## Data and methodology
- Sample: 37 policy decisions and six selected banks (SBI, PNB, Bank of Baroda, HDFC Bank, ICICI Bank and Axis Bank).
- Primary window: one trading day before through one trading day after each announcement; sensitivity windows of one and seven trading days.
- Market-adjusted returns: sum of daily adjusted stock returns minus Nifty 50 price-index returns, in percentage points.
- Event-level one-sample t tests, paired ownership differences, Pearson correlation and nominal 95% confidence intervals.

## Key findings
| Measure | Result |
|---|---:|
| Mean adjusted return | 0.219 pp |
| 95% confidence interval | -0.260 to 0.698 pp |
| Mean return p-value | 0.360 |
| Public-private difference p-value | 0.819 |
| Repo change correlation | 0.177 |
| Correlation p-value | 0.296 |

No primary hypothesis was rejected at 5%. This is not proof of no effect.

## Run the dashboard
```bash
pip install -r requirements.txt
streamlit run app.py
```
The statistical lab presents full-sample inference independently of exploratory filters.

## Reproduce the analysis
Place the original Yahoo Finance adjusted closing price input beside `analyze.py` as `prices.csv`, then run `python analyze.py`. Raw prices are excluded from the public package; check redistribution terms for derived data too. The supplied input is needed for exact reproduction.

## Limitations and research status
Working undergraduate study, not peer-reviewed. The primary analysis compares dividend-adjusted bank prices against a price-only benchmark; an official total-return benchmark sensitivity check and sample-based NSE return validation are documented below. Policy surprises, concurrent news and event dependence may affect inference. Selected banks and dates do not establish sector-wide or causal conclusions. AI-assisted coding and analysis; author review required.

## Independent validation and benchmark robustness
Independent NSE validation compared 36 daily returns derived from 72 official closing prices across six February announcement-date pairs (2020–2025). All matched within 0.000023 percentage points. This is sample-based validation, not a full historical audit. An official Nifty 50 Total Returns Index sensitivity analysis used 1,523 index records aligned to the original stock trading calendar. The three-day mean was 0.205 percentage points (95% CI −0.274 to 0.685; p = 0.391), ownership difference p = 0.819, and repo-change correlation r = 0.175 (p = 0.300). All nine tests across three windows remained insignificant at 5% under either benchmark.

See `price_comparison.csv` and `benchmark_comparison.csv` for numerical audit results (review redistribution terms before publishing). Official sources: [NSE reports](https://www.nseindia.com/all-reports) and [Nifty historical data](https://www.niftyindices.com/reports/historical-data). The live dashboard retains the original price-index specification.

## Selected references
- Prabu, A. E., Bhattacharyya, I., & Ray, P. (2016). Is the stock market impervious to monetary policy announcements: Evidence from emerging India. International Review of Economics & Finance, 46, 166–179. doi:10.1016/j.iref.2016.09.007.
- Prabu, A. E., Bhattacharyya, I., & Ray, P. (2020). Impact of monetary policy on the Indian stock market: Does the devil lie in the detail? Indian Economic Review, 55, 27–50. doi:10.1007/s41775-020-00078-2.
- Reserve Bank of India (2024). RBI Bulletin, monetary policy surprise analysis. https://www.rbi.org.in/Scripts/BS_ViewBulletin.aspx?Id=22929
