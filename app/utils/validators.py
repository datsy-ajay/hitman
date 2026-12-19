from datetime import date
from typing import Any, Mapping


REQUIRED_FIELDS = ("title", "amount", "category", "date")


def validate_expense_payload(payload: Any, partial: bool = False) -> dict[str, Any]:
    """Validate and normalize an expense request payload.

    When ``partial`` is true, omitted fields are allowed for updates, while
    fields that are present are still fully validated.
    """
    if not isinstance(payload, Mapping):
        raise ValueError("Request body must be a JSON object")

    if not partial:
        missing = [field for field in REQUIRED_FIELDS if field not in payload]
        if missing:
            raise ValueError(f"Missing required field(s): {', '.join(missing)}")

    allowed = set(REQUIRED_FIELDS) | {"description"}
    unknown = sorted(set(payload) - allowed)
    if unknown:
        raise ValueError(f"Unknown field(s): {', '.join(unknown)}")

    result: dict[str, Any] = {}
    for field, value in payload.items():
        if field in ("title", "category"):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} must be a non-empty string")
            result[field] = value.strip()
        elif field == "description":
            if value is None:
                result[field] = ""
            elif not isinstance(value, str):
                raise ValueError("description must be a string")
            else:
                result[field] = value.strip()
        elif field == "amount":
            if isinstance(value, bool):
                raise ValueError("amount must be a positive number")
            try:
                amount = float(value)
            except (TypeError, ValueError):
                raise ValueError("amount must be a positive number") from None
            if amount <= 0:
                raise ValueError("amount must be greater than zero")
            result[field] = amount
        elif field == "date":
            if not isinstance(value, str):
                raise ValueError("date must use YYYY-MM-DD format")
            try:
                date.fromisoformat(value)
            except ValueError:
                raise ValueError("date must use YYYY-MM-DD format") from None
            result[field] = value

    return result


def validate_date_range(start_date: str | None, end_date: str | None) -> None:
    """Validate optional ISO date-range query parameters."""
    for name, value in (("start_date", start_date), ("end_date", end_date)):
        if value is not None:
            try:
                date.fromisoformat(value)
            except ValueError:
                raise ValueError(f"{name} must use YYYY-MM-DD format") from None
    if start_date and end_date and start_date > end_date:
        raise ValueError("start_date must not be later than end_date")
