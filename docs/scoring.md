# Quality score formula

```
score = 100 − 50 × (balance-sheet-fail years / total years)
            − 5 × (restated fact rows / total fact rows)
```

Both rates are 0–1, so the score is 0–100 and floored at 0. A company
with no balance-sheet failures and no restatements scores 100.

Null rates are reported separately in dq_null_rates, not folded into
the score, because a null is usually a missing filing, not a wrong
number — and the two should not be confused in an interview.
