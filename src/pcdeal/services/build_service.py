from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy.orm import Session

from pcdeal.models import Build
from pcdeal.repositories import BuildRepository

from .errors import NotFoundError
from .validation import (
    normalize_currency,
    normalize_money,
    normalize_region,
    normalize_text,
    slugify,
    unique_build_slug,
)


ZERO = Decimal("0.00")


@dataclass(frozen=True)
class BuildTotals:
    target_total: Decimal
    maximum_total: Decimal
    purchased_total: Decimal
    remaining_target: Decimal
    projected_total: Decimal
    budget_difference: Decimal | None


class BuildService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = BuildRepository(session)

    def create_build(
        self,
        *,
        name: str,
        description: str | None = None,
        budget: Decimal | int | str | None = None,
        currency: str | None = "EUR",
        region: str | None = "AT",
    ) -> Build:
        normalized_name = normalize_text(name, "Build name")
        build = Build(
            slug=unique_build_slug(self.session, normalized_name),
            name=normalized_name,
            description=normalize_text(description, "Description", required=False),
            budget=normalize_money(budget, "Budget", required=False),
            currency=normalize_currency(currency),
            region=normalize_region(region),
        )
        return self.repository.add(build)

    def list_builds(self) -> list[Build]:
        return self.repository.list()

    def get_build(self, identifier: str) -> Build:
        build = self._find_build(identifier)
        if build is None:
            raise NotFoundError(f"Build not found: {identifier}")
        return build

    def update_build(
        self,
        identifier: str,
        *,
        name: str | None = None,
        description: str | None = None,
        budget: Decimal | int | str | None = None,
        currency: str | None = None,
        region: str | None = None,
    ) -> Build:
        build = self.get_build(identifier)

        if name is not None:
            build.name = normalize_text(name, "Build name")
            build.slug = unique_build_slug(self.session, build.name, exclude_id=build.id)
        if description is not None:
            build.description = normalize_text(description, "Description", required=False)
        if budget is not None:
            build.budget = normalize_money(budget, "Budget", required=False)
        if currency is not None:
            build.currency = normalize_currency(currency)
        if region is not None:
            build.region = normalize_region(region)

        self.session.flush()
        return build

    def rename_build(self, identifier: str, new_name: str) -> Build:
        return self.update_build(identifier, name=new_name)

    def delete_build(self, identifier: str) -> None:
        build = self.get_build(identifier)
        self.repository.delete(build)

    def _find_build(self, identifier: str) -> Build | None:
        normalized_identifier = identifier.strip()
        if normalized_identifier.isdigit():
            return self.repository.get_by_id(int(normalized_identifier))
        return self.repository.get_by_slug(slugify(normalized_identifier))

    def totals_for_build(self, build: Build) -> BuildTotals:
        target_total = ZERO
        maximum_total = ZERO
        purchased_total = ZERO
        remaining_target = ZERO

        for component in build.components:
            target_line = component.target_price * component.quantity
            maximum_line = component.maximum_price * component.quantity
            target_total += target_line
            maximum_total += maximum_line

            if component.purchased and component.purchase_price is not None:
                purchased_total += component.purchase_price
            else:
                remaining_target += target_line

        projected_total = purchased_total + remaining_target
        budget_difference = None if build.budget is None else build.budget - projected_total

        return BuildTotals(
            target_total=target_total,
            maximum_total=maximum_total,
            purchased_total=purchased_total,
            remaining_target=remaining_target,
            projected_total=projected_total,
            budget_difference=budget_difference,
        )
