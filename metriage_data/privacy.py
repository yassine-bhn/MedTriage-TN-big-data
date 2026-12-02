"""No-PII + no-secrets guards. Synthetic-only; pseudonymous IDs only.

These are *screening* checks, not a legal guarantee. `[[Clinical Safety
Compliance]]`, INPDP, not legal advice. Never log raw audio / patient images /
patient or doctor real names / phones / emails / addresses / DOB / secrets.
Model names, schema names, event types are NOT PII.
"""

from __future__ import annotations

import re
from typing import Any, Iterable

# Clearly personal-data keys that must never appear (exact or *_X / X_* / *_X_*).
FORBIDDEN_KEYS = {
    # person identity
    "name", "first_name", "last_name", "surname", "full_name", "patient_name",
    "subject_name", "doctor_name", "given_name", "family_name", "maiden_name",
    # contact
    "email", "email_address", "phone", "phone_number", "telephone", "mobile",
    "address", "street", "city", "zip", "zipcode", "postal_code", "postcode",
    # national / medical identifiers
    "ssn", "national_id", "national_number", "passport", "passport_number",
    "cin", "id_card", "patient_id", "mrn", "medical_record_number", "insurance",
    "insurance_number", "policy_number", "nhi",
    # birth / demographics that identify
    "dob", "date_of_birth", "birth_date", "birthdate",
    # raw clinical media / burned-in identifiers
    "raw_audio", "audio", "audio_data", "voice", "voice_data", "recording",
    "raw_recording", "raw_image", "patient_image", "dicom", "dicom_image",
    "photo", "scan_image", "burned_in_identifier", "burned_in_text",
    # secrets
    "password", "passwd", "secret", "secret_key", "token", "access_token",
    "refresh_token", "api_key", "apikey", "access_key", "secret_access_key",
    "private_key", "credential", "credentials", "authorization", "bearer",
    "aws_secret_access_key",
}
# Pseudonymous identifier keys explicitly allowed.
ALLOWED_ID_KEYS = {"subject_id", "case_id", "doctor_id", "event_id", "source_id", "pipeline_version"}
_VALUE_SCAN_SKIP_KEYS = ALLOWED_ID_KEYS | {"correlation_id", "event_id", "schema_version", "pipeline_version",
    "model_version", "model_name", "slot", "event_type", "schema_id", "split_key", "source", "wording",
    "label_source", "validation_state", "signature"}

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"(?<!\w)(\+?\d[\d\s().]{6,}\d)(?!\w)")
_SECRET_RE = re.compile(
    r"(-----BEGIN [A-Z ]*PRIVATE KEY-----|aws_secret_access_key|"
    r"xox[baprs]-|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})"
)

_SEP_RE = re.compile(r"[_\-\s]+")


def _norm_key(key: str) -> str:
    return _SEP_RE.sub("_", key.strip().lower()).strip("_")


_PERSONAL_PREFIXES = (
    "patient", "subject", "doctor", "nurse", "clinician", "user", "staff",
    "employee", "contact", "author", "witness", "prescriber", "volunteer",
    "first", "last", "family", "given",
)

def _key_is_forbidden(key: str) -> bool:
    k = _norm_key(key)
    if k in ALLOWED_ID_KEYS:
        return False
    if k in FORBIDDEN_KEYS:
        return True
    parts = k.split("_")
    if len(parts) > 1:
        # trailing forbidden token (but not a generic '*_name' like model_name/schema_name)
        last_two = "_".join(parts[-2:])
        if (parts[-1] in FORBIDDEN_KEYS and parts[-1] != "name") or last_two in FORBIDDEN_KEYS:
            return True
        # explicit personal-prefix + name, e.g. patient_name / doctor_name
        if parts[-1] == "name" and any(p in _PERSONAL_PREFIXES for p in parts[:-1]):
            return True
        # explicit personal-prefix + email/phone, e.g. patient_email, doctor_phone
        if parts[-1] in ("email", "phone", "telephone", "mobile") and any(p in _PERSONAL_PREFIXES for p in parts[:-1]):
            return True
    return False


def iter_strings(obj: Any, path: str = "") -> Iterable[tuple[str, str]]:
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from iter_strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def find_pii(obj: Any) -> list[str]:
    """Return human-readable violations; empty == clean (screening only)."""
    problems: list[str] = []

    def walk(o: Any, path: str) -> None:
        if isinstance(o, dict):
            for k, v in o.items():
                key = str(k)
                if _key_is_forbidden(key):
                    problems.append(f"forbidden key '{path + '.' if path else ''}{key}'")
                walk(v, f"{path}.{key}" if path else key)
        elif isinstance(o, (list, tuple)):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}]")
        elif isinstance(o, str):
            leaf = _norm_key(path.rsplit(".", 1)[-1].split("[")[0])
            skip_value_scan = leaf in _VALUE_SCAN_SKIP_KEYS or leaf.endswith("_id") or leaf.endswith("_version") or leaf.endswith("_hash")
            if not skip_value_scan and _EMAIL_RE.search(o):
                problems.append(f"email-like value at '{path}'")
            if _SECRET_RE.search(o):
                problems.append(f"secret-like value at '{path}'")
            m = None if skip_value_scan else _PHONE_RE.search(_UUID_RE.sub("", o))
            if m:
                digits = re.sub(r"\D", "", m.group(1))
                if m.group(1).strip().startswith("+") or len(digits) >= 8:
                    problems.append(f"phone-like value at '{path}'")

    walk(obj, "")
    return problems


def assert_no_pii(obj: Any) -> None:
    problems = find_pii(obj)
    if problems:
        raise ValueError("PII/secret screening failed: " + "; ".join(problems))
