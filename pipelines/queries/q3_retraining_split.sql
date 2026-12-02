-- Q3 (L4): frozen-split sizes + corrected share for retraining reproducibility. No PII; no test-for-selection.
SELECT split, COUNT(*) AS n, SUM(CASE WHEN was_corrected THEN 1 ELSE 0 END) AS corrected_n
FROM retraining GROUP BY split ORDER BY split;
