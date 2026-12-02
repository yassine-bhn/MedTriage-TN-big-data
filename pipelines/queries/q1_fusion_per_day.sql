-- Q1 (L4): fusion results per day + urgency mix, from HDFS Parquet warehouse (lite: local Parquet).
SELECT
  CAST(emitted_at AS DATE) AS day,
  urgency,
  COUNT(*) AS n,
  SUM(CASE WHEN red_flag THEN 1 ELSE 0 END) AS red_flag_n,
  ROUND(AVG(confidence), 4) AS avg_confidence
FROM fusion_result
GROUP BY CAST(emitted_at AS DATE), urgency
ORDER BY day, urgency;
