from decimal import Decimal

from rich.console import Console
from rich.table import Table

from pcdeal.models import Build, Component
from pcdeal.services import BuildTotals


def money(amount: Decimal | None, currency: str = "EUR") -> str:
    if amount is None:
        return "-"
    return f"{currency} {amount:,.2f}"


def component_name(component: Component) -> str:
    return f"{component.manufacturer} {component.model}"


def print_build_list(console: Console, builds: list[Build]) -> None:
    table = Table(title="PC Builds")
    table.add_column("ID", justify="right", no_wrap=True)
    table.add_column("Slug")
    table.add_column("Name")
    table.add_column("Budget", justify="right")
    table.add_column("Currency")
    table.add_column("Region")

    for build in builds:
        table.add_row(str(build.id), build.slug, build.name, money(build.budget, build.currency), build.currency, build.region)

    console.print(table)


def print_build_detail(console: Console, build: Build, totals: BuildTotals) -> None:
    console.print(f"[bold]{build.name.upper()}[/bold]")
    console.print(f"ID: {build.id}")
    console.print(f"Slug: {build.slug}")
    if build.description:
        console.print(build.description)
    console.print(f"Budget: {money(build.budget, build.currency)}")
    console.print(f"Currency: {build.currency}")
    console.print(f"Region: {build.region}")

    table = Table(show_header=True, header_style="bold")
    table.add_column("ID", justify="right", no_wrap=True)
    table.add_column("Category")
    table.add_column("Component")
    table.add_column("Qty", justify="right")
    table.add_column("Target", justify="right")
    table.add_column("Maximum", justify="right")
    table.add_column("Status")

    for component in build.components:
        status = "Purchased" if component.purchased else "Planned"
        table.add_row(
            str(component.id),
            component.category,
            component_name(component),
            str(component.quantity),
            money(component.target_price, component.currency),
            money(component.maximum_price, component.currency),
            status,
        )

    console.print(table)
    console.print(f"Target total:       {money(totals.target_total, build.currency)}")
    console.print(f"Maximum total:      {money(totals.maximum_total, build.currency)}")
    console.print(f"Purchased total:    {money(totals.purchased_total, build.currency)}")
    console.print(f"Remaining target:   {money(totals.remaining_target, build.currency)}")
    console.print(f"Projected total:    {money(totals.projected_total, build.currency)}")
    console.print(f"Budget difference:  {money(totals.budget_difference, build.currency)}")


def print_component_list(console: Console, components: list[Component]) -> None:
    table = Table(title="Components")
    table.add_column("ID", justify="right", no_wrap=True)
    table.add_column("Slug")
    table.add_column("Category")
    table.add_column("Component")
    table.add_column("Target", justify="right")
    table.add_column("Maximum", justify="right")
    table.add_column("Status")

    for component in components:
        table.add_row(
            str(component.id),
            component.slug,
            component.category,
            component_name(component),
            money(component.target_price, component.currency),
            money(component.maximum_price, component.currency),
            "Purchased" if component.purchased else "Planned",
        )

    console.print(table)


def print_component_detail(console: Console, component: Component) -> None:
    console.print(f"[bold]{component_name(component)}[/bold]")
    console.print(f"ID: {component.id}")
    console.print(f"Slug: {component.slug}")
    console.print(f"Build: {component.build.name}")
    console.print(f"Category: {component.category}")
    console.print(f"Part number: {component.part_number or '-'}")
    console.print(f"Quantity: {component.quantity}")
    console.print(f"Target price: {money(component.target_price, component.currency)}")
    console.print(f"Maximum price: {money(component.maximum_price, component.currency)}")
    console.print(f"Condition: {component.condition}")
    console.print(f"Purchased: {'yes' if component.purchased else 'no'}")
    if component.purchased:
        console.print(f"Purchase price: {money(component.purchase_price, component.currency)}")
        console.print(f"Purchase date: {component.purchase_date or '-'}")
        console.print(f"Purchase source: {component.purchase_source or '-'}")
    if component.notes:
        console.print(f"Notes: {component.notes}")
    _print_terms(console, "Search terms", component.search_terms)
    _print_terms(console, "Required terms", component.required_terms)
    _print_terms(console, "Excluded terms", component.excluded_terms)


def _print_terms(console: Console, label: str, terms: list[str]) -> None:
    console.print(f"{label}: {', '.join(terms) if terms else '-'}")
