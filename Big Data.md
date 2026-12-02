---
tags:
  - department/big-data
  - proposal
---

# Big Data Department

**Mission:** own **data platform + data governance + retraining loop**; turn validated doctor feedback into reproducible training data + **gated model versions**. Hybrid DB + warehouse + streaming is an explicit deliverable. Parent `[[MedTriage-TN MOC]]`. Source `[[med]]` §3/§5/§6(S6)/§9 + `[[datasets]]` + `[[models]]`. Related `[[Clinical AI - ML]]`, `[[Development]]`, `[[QA DevOps Docs]]`, `[[Clinical Safety Compliance]]`, `[[Product]]`. *Proposal; nothing verified.*

## Sprints / tracks

**Sprint 6** Kafka/HDFS/HBase/Spark retraining on real doctor-validated cases; **Platform track** S4→S6. Handoffs S4 outbox + event contract + `VALIDATED`. `SYN-02` is a fixture. Scope lever **L4 thin slice** (1 streaming job, 1 HBase table, 3 queries). **Production is Kafka + Spark + HDFS + HBase. `lite` is the local development profile.**

## Streaming (Kafka)

- **Kafka**; app **outbox**; **frozen event schema/contract** (M0); `SYN-02` synthetic event stream; **pseudonymous ID only**; no PII; reliable. Source `med.md` §3. `[[Development]]` produces; Big Data consumes. Fusion output event; doctor `VALIDATED` → retraining pool. 

## Spark

- **Spark Structured Streaming**; **Spark batch** builds retraining dataset from `VALIDATED` + doctor labels + corrections; landing; **HDFS Parquet warehouse**; queries. **Retraining job**; reproducible; registry. `Spark` version-compatible; `lite`. `SYN-01/02`. 

## Storage

- **HDFS Parquet** warehouse; **HBase** `predictions`, `feedback`; (**PostgreSQL** users/cases/reviews + `model_versions` + **Redis** = `[[Development]]`, not owned here); **model registry HF Hub + `model_versions`** (with ML + QA). 

## Retraining + MLOps gate

- Retrain; **gated promotion Sprint 6** (`ADR-0005`; **no regression under-triage + red-flag recall**; safety non-regression; metrics+CI; calibration); **first promotion owner**; **G3**; reproducible (data version/config/seed/command/env); `[[Clinical AI - ML]]` chooses model; Big Data provides data+gate; `[[QA DevOps Docs]]`. **One complete retraining cycle incl. gate S6.** 

## Data governance / stewardship (`DATASETS.md` + `MODELS.md` rules; shared with `[[QA DevOps Docs]]` steward)

- `DATASETS.md` **steward QA/DevOps/docs keeps format**; **row owners**; **S0-11** records the licence stated by the source.
- Real patient cases, real medicines, real pictures, real X-rays, and real doctor corrections are stored here and used for retraining. `.env` and API tokens stay out of git. **Attribution** → part 9 + model cards + app About + Word. `[[Clinical Safety Compliance]]`.
- **Splits**: patient/source/cluster; **never random image-level** on near-dups; **leakage + de-dup log before any metric**: exact hash dup; near-dup perceptual/embedding across train/val/test + sources; frozen split; source-confound; **test not used to choose model**; one row per check. 
- **Synthetic**: `SYN-01`, `SYN-02`; record generator + seed + schema; if hosted model writes text record model + provider output terms. 
- **Dataset card minimum**; **rejected/out-of-scope**; **no paths/filenames for volunteer**. 
- **Status**: `candidate→approved→in-use→retired`; `blocked`, `rejected`. 

## Boundary

Big Data owns pipeline + governance + gate mechanics + synthetic data; **ML owns model choice/training/metrics**; **clinical owns safety/wording**; **Development owns contract + app events + audit plumbing**; **QA owns steward format + CI/DoD**. 

## Decided

Production is Kafka + Spark + HDFS + HBase. `lite` is local. Real clinical data is in scope. `SYN-01` and `SYN-02` are fixtures. See `[[01-decisions]]` §7 and §9. `[[MedTriage-TN MOC]]`.
