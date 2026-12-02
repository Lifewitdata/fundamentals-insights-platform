# Company Fundamentals — Insights Report

*For non-technical readers. Every number below was measured from the
sample run of this pipeline: 85 companies, 2020–2024, 6 sectors,
4 countries (United States, India, Japan, United Kingdom). The sample
values are synthetic — realistic, but made up for testing — so read
the findings as "what this kind of analysis shows", not as real
company results. Tables behind each finding are in
`data/processed/analysis/`.*

## 1. Energy margins spiked in 2022 while Technology margins dipped

Energy's average net margin went from 11.9% in 2020 to 22.5% in 2022,
then back to 12.0% in 2024. Technology went the other way: 22.0% in
2020, down to 19.4% in 2022, back to 22.5% in 2024. Financials stayed
the most profitable sector throughout, at about 25% every year, and
Consumer Discretionary stayed the lowest, at about 7–8%.

**So what:** margins move by sector, not by the market as a whole.
A single "average margin" for all companies hides the story.

**Caveat:** these are averages across companies in each sector, and
the sample is synthetic.

## 2. 2021 was the broad growth year; 2022 split the sectors

Median revenue growth in 2021 was positive in every sector, from
+3.7% in Healthcare to +32.8% in Energy. In 2022 the sectors split:
Energy's median growth was +59.9%, while Technology's median was
−6.6%, Consumer Discretionary −2.8%, and Communication Services
−5.2%. Across all 340 company-years with a prior year, median growth
was +9.3%, but the mean was +24.2% — the mean is pulled up by a few
extreme jumps (see finding 3).

**So what:** report the median, not the mean. One or two wild
numbers move the average a lot; the median shows what the typical
company did.

**Caveat:** 2020 has no growth figure (there is no 2019 to compare
against), and country averages are pulled by single-company jumps.

## 3. Most suspicious jumps are bad data — and you can tell by what happens next

Five companies showed revenue growth above +685% in a single year:
Intel +1,085% in 2022, GSK +1,008% in 2024, HDFC Bank +890% in 2023,
McDonald's +854% in 2021, and Sony +685% in 2022. Four of the five
fell by about 85–90% the very next year (Intel −89%, McDonald's −89%,
HDFC Bank −90%, Sony −85%). A real business does not grow tenfold
and then shrink tenfold in twelve months.

Two jumps look real instead: Reliance grew +269% in 2022 and NVDA
+213% in 2023, and neither reversed the next year. The pipeline flags
both kinds — 13 suspicious rows in total — and a person decides.

**So what:** flag jumps, never delete them silently. The next year's
number is the evidence that separates a real acquisition from bad data.

**Caveat:** GSK's jump is in 2024, the last year in the data, so
there is no next year to check it against yet.

## 4. Leverage differs by sector, not by year

Median debt-to-equity was 1.07 for Financials, 0.58 for Consumer
Discretionary, 0.57 for Industrials, 0.47 for Energy, 0.44 for
Communication Services, 0.28 for Healthcare, and 0.25 for Technology.
Within Financials the middle half of companies sat between 0.91 and
1.29, so the difference is real, not one outlier. The ranking barely
moved from 2020 to 2024.

**So what:** compare a company's debt to its own sector, not to the
market average. A debt-to-equity of 1.0 is normal for a bank and high
for a software company.

**Caveat:** a bank's "revenue" is not the same concept as a
manufacturer's, so cross-sector leverage comparisons need care.

## 5. The data is mostly clean — the problems cluster in a few companies

The average data quality score is 99.2 out of 100, and the lowest
company scores 90.0. Of the 22 issues found, 13 are suspicious jumps,
6 are balance-sheet identity failures (assets ≠ liabilities +
equity by more than 2%), and 3 are negative equity. Eight
company-years were restated — filed twice — and the pipeline kept
the latest filing in each case.

**So what:** the warehouse is usable, and the work is investigating
a handful of companies, not fixing the whole dataset.

**Caveat:** the quality score is dominated by balance-sheet failures
in this sample, and the sample is small (85 companies). The full SEC
run on one real quarter (2025Q4: 3,832,977 rows, 5,786 companies)
scored 90.9 on average — lower, as real filings are messier.

---

*How to reproduce: `python pipeline/run_all.py --sample`, then read
`data/processed/analysis/`. Revenue and profit move together
(correlation 0.88 overall, 0.90–1.00 within sectors), but that is
mostly company size — big companies have big revenue and big profit —
so do not read it as "growth causes profit".*
