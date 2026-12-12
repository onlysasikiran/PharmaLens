import math
import re

import pandas as pd

from .study import CATEGORIES, DATA_FIELDS, FIELDS, METRICS, RAW_FIELDS

LOG_FIELDS = ("response_id", "company_id", "field", "raw_value", "clean_value", "action", "reason")
CATEGORY_MAP = {
    field: {option.casefold(): option for option in options}
    for field, options in CATEGORIES.items()
}


def clean_value(field, raw_value):
    if pd.isna(raw_value) or not str(raw_value).strip():
        return None, "missing", "No response"

    value = str(raw_value).strip()
    if field in CATEGORY_MAP:
        standard = CATEGORY_MAP[field].get(value.casefold())
        if standard is None:
            return None, "invalid", "Unknown category"
    else:
        unit = METRICS.get(field, ("", "", "count"))[2]
        number_text = value.removesuffix("%").strip() if unit == "%" else value
        bounds = {"%": (0, 100), "score": (1, 5), "count": (1, math.inf)}
        low, high = bounds[unit]
        try:
            number = float(number_text)
        except ValueError:
            return None, "invalid", "Expected a number"
        if not math.isfinite(number) or not low <= number <= high:
            return None, "invalid", f"Expected {low}–{high:g}"
        if unit != "%" and not number.is_integer():
            return None, "invalid", "Expected a whole number"
        standard = number if unit == "%" else int(number)
        if number_text == value == str(raw_value):
            return standard, None, None

    if standard != raw_value:
        return standard, "normalized", "Standardized representation"
    return standard, None, None


def clean(raw):
    missing_fields = set(RAW_FIELDS) - set(raw.columns)
    if missing_fields:
        raise ValueError(f"Missing fields: {', '.join(sorted(missing_fields))}")

    cleaned, log, excluded = [], [], []
    seen = set()
    for row in raw.loc[:, RAW_FIELDS].to_dict("records"):
        company = str(row["company_id"]).strip().upper()
        reason = None
        if not re.fullmatch(r"CX|P[0-9]{3,}", company):
            reason = "Invalid company ID"
        elif company in seen:
            reason = "Duplicate company ID; first response retained"
        if reason:
            log.append((row["response_id"], company, "company_id", row["company_id"], None, "excluded", reason))
            excluded.append({**row, "reason": reason})
            continue

        seen.add(company)
        result = {"company_id": company}
        if company != row["company_id"]:
            log.append((row["response_id"], company, "company_id", row["company_id"], company, "normalized", "Standardized company ID"))
        for field in FIELDS:
            raw_value = row[field]
            value, action, note = clean_value(field, raw_value)
            result[field] = value
            if action:
                log.append((row["response_id"], company, field, raw_value, value, action, note))
        cleaned.append(result)

    return (
        pd.DataFrame(cleaned, columns=DATA_FIELDS).convert_dtypes(),
        pd.DataFrame(log, columns=LOG_FIELDS),
        pd.DataFrame(excluded, columns=(*RAW_FIELDS, "reason")),
    )
