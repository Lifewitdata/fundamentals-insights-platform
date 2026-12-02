-- Company names are cleaned in Python (src/transform/cleaning.py),
-- because the suffix list is easier to keep there. This file documents
-- the rule in SQL for reference:
--   lower(name), strip punctuation, drop Inc / Ltd / Corp / Plc / Co.
-- Example: 'Apple Inc.' -> 'apple'; 'APPLE INC' -> 'apple'.
SELECT cik, ticker, name AS name_raw,
       lower(regexp_replace(name, '[^a-zA-Z0-9 ]', ' ', 'g')) AS name_lowered
FROM sub_std LIMIT 5;
