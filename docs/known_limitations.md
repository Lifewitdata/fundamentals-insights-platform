# Known limitations

- **SEC data is US-focused.** The bulk files cover US-listed
  companies. The word "global" in this project rests on the sample
  (India, Japan, UK) and the yfinance fundamentals add-on for
  non-US tickers — not on SEC coverage alone.
- **Sample is synthetic.** The 85 companies use real tickers and
  names, but the values are generated. The full SEC download is the
  real data, and it was not run in this environment.
- **Currency.** No FX conversion is applied. Absolute revenue cannot
  be compared across countries; only ratios and growth rates can.
- **World Bank data is context only.** GDP and inflation are used to
  describe a country, never to adjust a company's numbers.
- **yfinance fundamentals are annual and sometimes incomplete.**
  A ticker with no fundamentals is logged and skipped, not filled in.
- **Balance-sheet identity tolerance is 2%.** Small rounding
  differences in filings can sit inside that tolerance and will not
  be flagged.
- **Outlier flags are statistical, not verdicts.** A flagged jump
  can be real (an acquisition) or bad data. The report says which
  the evidence points to, case by case.
- **Full SEC mode, measured 2026-12-02.** One quarter (2025Q4)
  downloaded and run end to end: 3,832,977 bronze num rows,
  5,786 companies, 115,201 fact rows, 5,931 company-years,
  3,119 dq_issues, average quality score 90.9. Balance-sheet
  identity failed for 913 of 5,887 companies with complete data
  (15.5%). Some of those are real filing differences (banks report
  the identity differently, and the 2% tolerance is strict); the
  rest are a known area to improve, starting with the segments
  rule documented in assumptions.md.
