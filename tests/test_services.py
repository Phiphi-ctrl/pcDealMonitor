from datetime import date
from decimal import Decimal

import pytest

from pcdeal.database import session_scope
from pcdeal.services import BuildService, ComponentService, NotFoundError, ValidationError


def test_build_component_purchase_totals_persist_after_restart(tmp_path):
    db_path = tmp_path / "pcdeal.db"

    with session_scope(db_path) as session:
        build = BuildService(session).create_build(name="Main Gaming PC", budget="2200", currency="EUR", region="AT")
        parts = ComponentService(session)
        parts.add_component(
            build_identifier=build.slug,
            category="cpu",
            manufacturer="AMD",
            model="Ryzen 7 9800X3D",
            target_price="400",
            maximum_price="430",
        )
        psu = parts.add_component(
            build_identifier=build.slug,
            category="power_supply",
            manufacturer="Corsair",
            model="RM850e",
            target_price="130",
            maximum_price="155",
        )
        parts.mark_purchased(
            psu.slug,
            purchase_price="139.90",
            purchase_date=date(2026, 7, 17),
            purchase_source="Example Store",
        )

    with session_scope(db_path) as session:
        service = BuildService(session)
        loaded = service.get_build("main-gaming-pc")
        totals = service.totals_for_build(loaded)

    assert loaded.name == "Main Gaming PC"
    assert len(loaded.components) == 2
    assert totals.target_total == Decimal("530.00")
    assert totals.maximum_total == Decimal("585.00")
    assert totals.purchased_total == Decimal("139.90")
    assert totals.remaining_target == Decimal("400.00")
    assert totals.projected_total == Decimal("539.90")
    assert totals.budget_difference == Decimal("1660.10")


def test_component_terms_are_stored(tmp_path):
    db_path = tmp_path / "pcdeal.db"

    with session_scope(db_path) as session:
        build = BuildService(session).create_build(name="Term Test")
        component = ComponentService(session).add_component(
            build_identifier=build.slug,
            category="memory",
            manufacturer="G.Skill",
            model="Trident Z5 Neo RGB 32 GB DDR5-6000 CL30",
            target_price="200",
            maximum_price="250",
            search_terms=["Trident Z5 Neo, F5-6000J3038F16GX2-TZ5NR"],
            required_terms=["32GB", "DDR5", "6000", "CL30"],
            excluded_terms=["DDR4", "SO-DIMM", "defective"],
        )

    with session_scope(db_path) as session:
        loaded = ComponentService(session).get_component(component.slug)

    assert loaded.search_terms == ["Trident Z5 Neo", "F5-6000J3038F16GX2-TZ5NR"]
    assert loaded.required_terms == ["32GB", "DDR5", "6000", "CL30"]
    assert loaded.excluded_terms == ["DDR4", "SO-DIMM", "defective"]


def test_rejects_invalid_price_range(tmp_path):
    db_path = tmp_path / "pcdeal.db"

    with session_scope(db_path) as session:
        build = BuildService(session).create_build(name="Invalid Price Test")
        with pytest.raises(ValidationError, match="Maximum price cannot be lower"):
            ComponentService(session).add_component(
                build_identifier=build.slug,
                category="gpu",
                manufacturer="NVIDIA",
                model="RTX 5070 Ti",
                target_price="950",
                maximum_price="850",
            )


def test_deleting_build_removes_components(tmp_path):
    db_path = tmp_path / "pcdeal.db"

    with session_scope(db_path) as session:
        build_service = BuildService(session)
        build = build_service.create_build(name="Delete Test")
        component = ComponentService(session).add_component(
            build_identifier=build.slug,
            category="case",
            manufacturer="Fractal",
            model="North",
            target_price="120",
            maximum_price="150",
        )
        component_slug = component.slug
        build_service.delete_build(build.slug)

    with session_scope(db_path) as session:
        with pytest.raises(NotFoundError):
            ComponentService(session).get_component(component_slug)


def test_services_accept_numeric_identifiers(tmp_path):
    db_path = tmp_path / "pcdeal.db"

    with session_scope(db_path) as session:
        build = BuildService(session).create_build(name="Numeric ID Test")
        component = ComponentService(session).add_component(
            build_identifier=str(build.id),
            category="case_fan",
            manufacturer="Jonsbo",
            model="ZB-120 ARGB",
            target_price="11",
            maximum_price="12",
        )

    with session_scope(db_path) as session:
        build = BuildService(session).get_build("1")
        component = ComponentService(session).get_component("1")

    assert build.name == "Numeric ID Test"
    assert component.model == "ZB-120 ARGB"
