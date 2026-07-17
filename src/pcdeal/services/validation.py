from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re
import unicodedata

from sqlalchemy import select
from sqlalchemy.orm import Session

from pcdeal.models import Build, Component

from .errors import ValidationError

CENT = Decimal("0.01")
VALID_CONDITIONS = {"new", "used", "refurbished", "any"}


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized.lower()).strip("-")
    return slug or "item"


def normalize_text(value: str | None, field_name: str, *, required: bool = True) -> str | None:
    if value is None:
        if required:
            raise ValidationError(f"{field_name} is required.")
        return None

    normalized = value.strip()
    if required and not normalized:
        raise ValidationError(f"{field_name} is required.")
    return normalized or None


def normalize_currency(value: str | None, *, default: str = "EUR") -> str:
    currency = (value or default).strip().upper()
    if len(currency) != 3 or not currency.isalpha():
        raise ValidationError("Currency must be a 3-letter code.")
    return currency


def normalize_region(value: str | None, *, default: str = "AT") -> str:
    region = (value or default).strip().upper()
    if not region:
        raise ValidationError("Region is required.")
    return region


def normalize_money(value: Decimal | int | str | None, field_name: str, *, required: bool = True) -> Decimal | None:
    if value is None:
        if required:
            raise ValidationError(f"{field_name} is required.")
        return None

    try:
        amount = Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid amount.") from exc

    if amount <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return amount


def normalize_quantity(value: int | None) -> int:
    quantity = 1 if value is None else value
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than zero.")
    return quantity


def normalize_condition(value: str | None) -> str:
    condition = (value or "new").strip().lower()
    if condition not in VALID_CONDITIONS:
        allowed = ", ".join(sorted(VALID_CONDITIONS))
        raise ValidationError(f"Condition must be one of: {allowed}.")
    return condition


def normalize_terms(values: list[str] | tuple[str, ...] | None) -> list[str]:
    if not values:
        return []

    terms: list[str] = []
    for value in values:
        for raw_term in value.split(","):
            term = raw_term.strip()
            if term and term not in terms:
                terms.append(term)
    return terms


def validate_price_range(target_price: Decimal, maximum_price: Decimal) -> None:
    if maximum_price < target_price:
        raise ValidationError("Maximum price cannot be lower than target price.")


def unique_build_slug(session: Session, name: str, *, exclude_id: int | None = None) -> str:
    return _unique_slug(session, Build, slugify(name), exclude_id=exclude_id)


def unique_component_slug(
    session: Session,
    manufacturer: str,
    model: str,
    *,
    exclude_id: int | None = None,
) -> str:
    return _unique_slug(session, Component, slugify(f"{manufacturer} {model}"), exclude_id=exclude_id)


def _unique_slug(
    session: Session,
    model: type[Build] | type[Component],
    base_slug: str,
    *,
    exclude_id: int | None = None,
) -> str:
    slug = base_slug
    suffix = 2
    while _slug_exists(session, model, slug, exclude_id):
        slug = f"{base_slug}-{suffix}"
        suffix += 1
    return slug


def _slug_exists(
    session: Session,
    model: type[Build] | type[Component],
    slug: str,
    exclude_id: int | None,
) -> bool:
    statement = select(model.id).where(model.slug == slug)
    if exclude_id is not None:
        statement = statement.where(model.id != exclude_id)
    return session.scalar(statement) is not None
