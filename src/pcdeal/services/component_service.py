from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from pcdeal.models import Component
from pcdeal.repositories import ComponentRepository

from .build_service import BuildService
from .errors import NotFoundError, ValidationError
from .validation import (
    normalize_condition,
    normalize_currency,
    normalize_money,
    normalize_quantity,
    normalize_terms,
    normalize_text,
    slugify,
    unique_component_slug,
    validate_price_range,
)


class ComponentService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = ComponentRepository(session)
        self.build_service = BuildService(session)

    def add_component(
        self,
        *,
        build_identifier: str,
        category: str,
        manufacturer: str,
        model: str,
        target_price: Decimal | int | str,
        maximum_price: Decimal | int | str,
        part_number: str | None = None,
        quantity: int | None = 1,
        currency: str | None = "EUR",
        condition: str | None = "new",
        notes: str | None = None,
        search_terms: list[str] | tuple[str, ...] | None = None,
        required_terms: list[str] | tuple[str, ...] | None = None,
        excluded_terms: list[str] | tuple[str, ...] | None = None,
    ) -> Component:
        build = self.build_service.get_build(build_identifier)
        normalized_manufacturer = normalize_text(manufacturer, "Manufacturer")
        normalized_model = normalize_text(model, "Model")
        normalized_target = normalize_money(target_price, "Target price")
        normalized_maximum = normalize_money(maximum_price, "Maximum price")
        validate_price_range(normalized_target, normalized_maximum)

        component = Component(
            build_id=build.id,
            slug=unique_component_slug(self.session, normalized_manufacturer, normalized_model),
            category=normalize_text(category, "Category").lower(),
            manufacturer=normalized_manufacturer,
            model=normalized_model,
            part_number=normalize_text(part_number, "Part number", required=False),
            quantity=normalize_quantity(quantity),
            target_price=normalized_target,
            maximum_price=normalized_maximum,
            currency=normalize_currency(currency, default=build.currency),
            condition=normalize_condition(condition),
            notes=normalize_text(notes, "Notes", required=False),
            search_terms=normalize_terms(search_terms),
            required_terms=normalize_terms(required_terms),
            excluded_terms=normalize_terms(excluded_terms),
        )
        return self.repository.add(component)

    def get_component(self, identifier: str) -> Component:
        component = self._find_component(identifier)
        if component is None:
            raise NotFoundError(f"Component not found: {identifier}")
        return component

    def list_components(self, build_identifier: str) -> list[Component]:
        build = self.build_service.get_build(build_identifier)
        return self.repository.list_for_build(build.id)

    def update_component(
        self,
        identifier: str,
        *,
        category: str | None = None,
        manufacturer: str | None = None,
        model: str | None = None,
        part_number: str | None = None,
        quantity: int | None = None,
        target_price: Decimal | int | str | None = None,
        maximum_price: Decimal | int | str | None = None,
        currency: str | None = None,
        condition: str | None = None,
        notes: str | None = None,
        search_terms: list[str] | tuple[str, ...] | None = None,
        required_terms: list[str] | tuple[str, ...] | None = None,
        excluded_terms: list[str] | tuple[str, ...] | None = None,
    ) -> Component:
        component = self.get_component(identifier)

        if category is not None:
            component.category = normalize_text(category, "Category").lower()
        if manufacturer is not None:
            component.manufacturer = normalize_text(manufacturer, "Manufacturer")
        if model is not None:
            component.model = normalize_text(model, "Model")
        if manufacturer is not None or model is not None:
            component.slug = unique_component_slug(
                self.session,
                component.manufacturer,
                component.model,
                exclude_id=component.id,
            )
        if part_number is not None:
            component.part_number = normalize_text(part_number, "Part number", required=False)
        if quantity is not None:
            component.quantity = normalize_quantity(quantity)
        if target_price is not None:
            component.target_price = normalize_money(target_price, "Target price")
        if maximum_price is not None:
            component.maximum_price = normalize_money(maximum_price, "Maximum price")
        validate_price_range(component.target_price, component.maximum_price)
        if currency is not None:
            component.currency = normalize_currency(currency)
        if condition is not None:
            component.condition = normalize_condition(condition)
        if notes is not None:
            component.notes = normalize_text(notes, "Notes", required=False)
        if search_terms is not None:
            component.search_terms = normalize_terms(search_terms)
        if required_terms is not None:
            component.required_terms = normalize_terms(required_terms)
        if excluded_terms is not None:
            component.excluded_terms = normalize_terms(excluded_terms)

        self.session.flush()
        return component

    def remove_component(self, identifier: str) -> None:
        component = self.get_component(identifier)
        self.repository.delete(component)

    def _find_component(self, identifier: str) -> Component | None:
        normalized_identifier = identifier.strip()
        if normalized_identifier.isdigit():
            return self.repository.get_by_id(int(normalized_identifier))
        return self.repository.get_by_slug(slugify(normalized_identifier))

    def mark_purchased(
        self,
        identifier: str,
        *,
        purchase_price: Decimal | int | str,
        purchase_date: date | None = None,
        purchase_source: str | None = None,
    ) -> Component:
        component = self.get_component(identifier)
        component.purchased = True
        component.purchase_price = normalize_money(purchase_price, "Purchase price")
        component.purchase_date = purchase_date or date.today()
        component.purchase_source = normalize_text(purchase_source, "Purchase source", required=False)
        self.session.flush()
        return component

    def unpurchase(self, identifier: str) -> Component:
        component = self.get_component(identifier)
        if not component.purchased:
            raise ValidationError("Component is not marked as purchased.")
        component.purchased = False
        component.purchase_price = None
        component.purchase_date = None
        component.purchase_source = None
        self.session.flush()
        return component
