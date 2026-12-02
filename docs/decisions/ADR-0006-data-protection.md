# ADR-0006 (Big Data) — real clinical data

References `docs/adr/ADR-0006.md` and `[[01-decisions]]` §7. **Decided (user, 2026-12-02).** The platform stores and trains on real doctor input, real patient cases, real medicines, real clinical pictures, and real X-rays. `SYN-01` / `SYN-02` are pipeline fixtures only. `.env` and API tokens are not committed. Dataset cards record the licence stated by the source. Screening lives in `metriage_data.privacy` for secrets, not to reject real clinical records.
