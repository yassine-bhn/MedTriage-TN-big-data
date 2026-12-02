-- Q2 (L4): doctor-validated rate + correction rate per specialty (retraining signal). No PII.
SELECT
  json_extract_scalar(original_prediction, '$.specialty') AS specialty,
  COUNT(*) AS validated_n,
  SUM(CASE WHEN corrections IS NOT NULL AND json_array_length(corrections) > 0 THEN 1 ELSE 0 END) AS corrected_n,
  ROUND(SUM(CASE WHEN corrections IS NOT NULL AND json_array_length(corrections) > 0 THEN 1 ELSE 0 END) / COUNT(*), 4) AS correction_rate
FROM doctor_validated
GROUP BY json_extract_scalar(original_prediction, '$.specialty')
ORDER BY validated_n DESC;
