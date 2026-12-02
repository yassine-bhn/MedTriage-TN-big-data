-- HBase `predictions` table. No PII. pseudonymous keys. Compatible HBase 2.x.
-- L4 = this table + `feedback`.
CREATE 'predictions',
  {NAME => 'meta',  VERSIONS => 3, COMPRESSION => 'SNAPPY', BLOOMFILTER => 'ROW'},
  {NAME => 'p',     VERSIONS => 3, COMPRESSION => 'SNAPPY', BLOOMFILTER => 'ROW'},
  {NAME => 'imaging', VERSIONS => 3, COMPRESSION => 'SNAPPY'}

-- RowKey: <case_id>#<emitted_at_iso8601>#<event_id>   (pseudonymous; stable; recency via emitted_at)
--   meta:event_id, meta:event_type=FUSION_RESULT, meta:schema_version, meta:emitted_at,
--        meta:subject_id(pseudo), meta:source, meta:pipeline_version, meta:model_versions(json)
--   p:urgency, p:red_flag, p:red_flag_rules_fired(json), p:specialty, p:possible_conditions(json),
--      p:symptoms(json), p:confidence, p:partial
--   imaging:imaging_findings(json)
