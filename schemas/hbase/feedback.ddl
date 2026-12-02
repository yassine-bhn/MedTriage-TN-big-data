-- HBase `feedback` table (DOCTOR_VALIDATED / retraining pool). No PII. pseudonymous.
CREATE 'feedback',
  {NAME => 'meta', VERSIONS => 3, COMPRESSION => 'SNAPPY', BLOOMFILTER => 'ROW'},
  {NAME => 'd',    VERSIONS => 3, COMPRESSION => 'SNAPPY', BLOOMFILTER => 'ROW'},
  {NAME => 'corr', VERSIONS => 3, COMPRESSION => 'SNAPPY'}

-- RowKey: <case_id>#<event_id>   (pseudonymous)
--   meta:event_id, meta:event_type=DOCTOR_VALIDATED, meta:schema_version, meta:emitted_at,
--        meta:subject_id(pseudo), meta:source, meta:pipeline_version, meta:model_versions(json)
--   d:validated=true, d:doctor_id(pseudo), d:original_prediction(json), d:final_label(json),
--      d:validation_state=VALIDATED, d:reviewed_at
--   corr:corrections(json), corr:was_corrected
