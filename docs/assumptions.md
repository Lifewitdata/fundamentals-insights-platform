# Assumptions — read this before quoting any number

1. **Metric mapping.** Hundreds of SEC tags map to 8 standard metrics
   in `config/metric_mapping.yaml`. Revenue covers Revenues,
   RevenueFromContractWithCustomerExcludingAssessedTax, SalesRevenueNet
   and similar. Where two tags could both apply, the mapping file is
   the single source of truth; the cleaning SQL joins on it.
2. **Restatements.** When a company files twice for the same period,
   the latest filing wins (ROW_NUMBER ordered by filed_date DESC).
   The older value is not used anywhere. `is_restated` marks the
   periods this happened to.
3. **Fiscal year.** `fiscal_year` is the calendar year of the period
   end in the sample, except India, where the year ends 31 March.
   In full SEC data the fiscal year comes from the filing itself.
4. **Currency.** Values are stored in the company's reporting
   currency and never converted in the pipeline. Cross-country
   comparisons use ratios, margins, and growth rates — never absolute
   revenue. If you need one currency, convert at the period-end rate
   and say so.
5. **Sample data.** The 84-company sample is synthetic (seed 42).
   Revenue, margins, and debt are generated from sector-realistic
   distributions. Do not present sample numbers as real company
   results.
6. **Financials revenue.** For banks, "revenue" in the filings is
   not the same concept as for a manufacturer. Sector comparisons
   involving Financials should be read with that caveat.
7. **Annual grain.** The sample is annual (FY). Full SEC data is
   quarterly; the same pipeline handles both because the mart groups
   by fiscal_year.
8. **Real SEC sub.txt has no ticker, sector, or currency.** The bulk
   files carry CIK, name, SIC code, country, form, and fiscal year.
   The pipeline normalises both shapes into `sub_std` (see
   `src/transform/staging.py`): ticker is NULL for real filings,
   currency is USD, and sector is approximated from the SIC code's
   first two digits. That sector is approximate, not exact — it is
   good enough for a sector roll-up, not for claiming a company is
   in a precise industry.
9. **Only monetary units are kept.** The fact table keeps rows whose
   unit is a currency (USD, EUR, GBP, JPY, INR, CAD, CHF, AUD, CNY).
   Share counts and per-share figures are excluded by design.
10. **Restatements are common in full SEC data.** Quarterly filings
    re-report earlier periods, so most company-periods appear in
    more than one filing. `is_restated` therefore means "filed more
    than once", not "the numbers were wrong". The quality score only
    charges 5 points for it, and the dedup still keeps the latest
    filing's value.
11. **Tag priority.** When two tags map to one metric for the same
    period (for example Assets and AssetsCurrent), the fact table
    keeps the preferred tag — first in the mapping list — not an
    arbitrary one.
12. **Mart takes the latest period, not the sum.** A fiscal year can
    hold four quarter-ends in real SEC data. Balance-sheet items are
    point-in-time stocks, so adding them would quadruple them.
    Revenue in SEC filings is year-to-date, so the latest period's
    value is the full-year figure. The mart therefore keeps the
    latest period_end per company, metric, and year.
13. **Consolidated rows only.** Real SEC num.txt mixes the consolidated
    total with segment breakdowns under the same tag and date.
    The fact table keeps only rows where `segments` IS NULL, and
    prefers the largest `qtrs` (the most complete year-to-date
    figure). Without this rule the pipeline once picked an arbitrary
    segment as the company total, and the balance-sheet check failed
    for more than half of all companies.
