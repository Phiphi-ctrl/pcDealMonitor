from datetime import date
from decimal import Decimal
from typing import Annotated

import typer
from rich.console import Console

from . import __version__
from .database import initialize_database, session_scope
from .services import BuildService, ComponentService, PcdealError, ValidationError
from .ui import print_build_detail, print_build_list, print_component_detail, print_component_list


console = Console()
CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}

APP_HELP = """
Local terminal app for planning a PC build, storing target prices, and tracking purchased components.

Data is stored locally in SQLite. By default the database is `data/pcdeal.db`; set `PCDEAL_DB_PATH`
to use another database file for testing or temporary runs.

Identifiers: build and part arguments accept either the numeric ID shown in tables or the generated slug.
"""

DETAILED_HELP = """
PC Deal Monitor (pcdeal)

Usage:
  pcdeal [--help] [--version] <command> [arguments] [options]
  pcdeal build <command> [arguments] [options]
  pcdeal part <command> [arguments] [options]

Storage:
  Default database: data/pcdeal.db
  Override database: PCDEAL_DB_PATH=/path/to/file.db
  Scope: local SQLite only. No provider access or web scraping is implemented yet.

Identifiers:
  <build> accepts a numeric build ID or generated build slug.
  <part> accepts a numeric component ID or generated component slug.
  IDs are shown in build lists, part lists, component detail, and build overviews.

Global commands:
  pcdeal --help
      Show this detailed command and attribute reference.

  pcdeal --version
      Show the application version.

  pcdeal init
      Create the SQLite database tables if they do not already exist.

Build commands:
  pcdeal build create [NAME] [--budget AMOUNT] [--currency CODE] [--region REGION] [--description TEXT]
      Create a build. If NAME is omitted, the CLI prompts for it.

  pcdeal build list
      List all builds with ID, slug, name, budget, currency, and region.

  pcdeal build show <build>
      Show build metadata, component table, purchase status, and totals.

  pcdeal build edit <build> [--name TEXT] [--budget AMOUNT] [--currency CODE] [--region REGION] [--description TEXT]
      Update build metadata.

  pcdeal build rename <build> <new-name>
      Rename a build and regenerate its slug.

  pcdeal build delete <build> [--yes]
      Delete a build and its components. Without --yes, the CLI asks for confirmation.

Build attributes:
  id             Numeric database ID.
  slug           Generated command-friendly identifier.
  name           Human-readable build name.
  description    Optional build description.
  budget         Maximum desired total budget.
  currency       Three-letter default currency, initially EUR.
  region         Shopping region, initially AT.
  created_at     Creation timestamp.
  updated_at     Last update timestamp.

Part commands:
  pcdeal part add <build> --category TEXT --manufacturer TEXT --model TEXT --target-price AMOUNT --maximum-price AMOUNT [options]
      Add a component to a build. Missing required fields are prompted interactively.

  pcdeal part list <build>
      List all components assigned to a build.

  pcdeal part show <part>
      Show all saved fields for one component.

  pcdeal part edit <part> [component options]
      Update component details, prices, matching terms, notes, condition, or quantity.

  pcdeal part remove <part> [--yes]
      Remove one component. Without --yes, the CLI asks for confirmation.

  pcdeal part purchase <part> --price AMOUNT [--date YYYY-MM-DD] [--source TEXT]
      Mark a component as purchased and record purchase information.

  pcdeal part unpurchase <part>
      Clear purchase information and mark a component as planned again.

Component attributes:
  id               Numeric database ID.
  build_id         Parent build ID.
  slug             Generated command-friendly identifier.
  category         Component category.
  manufacturer     Product manufacturer.
  model            Exact model name.
  part_number      Optional manufacturer part number.
  quantity         Required quantity.
  target_price     Price considered a good purchase.
  maximum_price    Highest acceptable purchase price.
  currency         Three-letter price currency.
  condition        One of: new, used, refurbished, any.
  notes            Optional free-form notes.
  search_terms     Search terms for future providers.
  required_terms   Terms future matching should require.
  excluded_terms   Terms future matching should reject.
  purchased        Whether the component has been purchased.
  purchase_price   Actual purchase price.
  purchase_date    Purchase date as YYYY-MM-DD.
  purchase_source  Store or seller.
  created_at       Creation timestamp.
  updated_at       Last update timestamp.

Component add/edit options:
  --category TEXT          Category such as cpu, gpu, ram, case, psu, case_fan, other.
  --manufacturer TEXT      Product manufacturer.
  --model TEXT             Exact product model.
  --target-price AMOUNT    Desired purchase price. Must be greater than zero.
  --maximum-price AMOUNT   Highest acceptable price. Cannot be below target price.
  --part-number TEXT       Manufacturer part number.
  --quantity INTEGER       Required quantity. Must be greater than zero.
  --currency CODE          Three-letter currency code. Defaults to the build currency.
  --condition TEXT         One of: new, used, refurbished, any.
  --notes TEXT             Free-form notes.
  --search-term TEXT       Search term. Repeat the option or comma-separate values.
  --required-term TEXT     Required term. Repeat the option or comma-separate values.
  --excluded-term TEXT     Excluded term. Repeat the option or comma-separate values.

Build totals shown by `pcdeal build show`:
  target_total        Sum of target prices times quantity.
  maximum_total       Sum of maximum prices times quantity.
  purchased_total     Sum of recorded purchase prices.
  remaining_target    Target total for unpurchased components.
  projected_total     Purchased total plus remaining target.
  budget_difference   Build budget minus projected total.

Validation:
  Prices and quantities must be greater than zero.
  Maximum price cannot be lower than target price.
  Currency must be a three-letter code.
  Purchase date must use YYYY-MM-DD.
  Delete commands ask for confirmation unless --yes is passed.

Examples:
  pcdeal build create "Jonsplus" --budget 2200 --currency EUR --region AT
  pcdeal part add jonsplus --category cpu --manufacturer AMD --model "Ryzen 7 9800X3D" --target-price 400 --maximum-price 430
  pcdeal part add 1 --category ram --manufacturer G.Skill --model "Trident Z5 Neo" --target-price 200 --maximum-price 250 --required-term DDR5 --excluded-term DDR4
  pcdeal build show jonsplus
  pcdeal part purchase 3 --price 398.90 --date 2026-07-17 --source "Example Store"
  pcdeal part remove 8 --yes

Not implemented yet:
  automatic providers, scraping, manual listing commands, price observation commands,
  listing normalization, deterministic matching, price classification, price history views,
  scheduled monitoring, alerts, import commands, or export commands.
"""

BUILD_HELP = """
Create, inspect, edit, rename, and delete PC build records.

Every build has a numeric ID and a generated slug. Commands that take <build> accept either form.
"""

PART_HELP = """
Add, inspect, edit, remove, purchase, and unpurchase components assigned to a build.

Every component has a numeric ID and a generated slug. Commands that take <part> accept either form.
"""

app = typer.Typer(
    help=APP_HELP,
    invoke_without_command=True,
    add_help_option=False,
    context_settings=CONTEXT_SETTINGS,
    rich_markup_mode=None,
)
build_app = typer.Typer(
    help=BUILD_HELP,
    no_args_is_help=True,
    context_settings=CONTEXT_SETTINGS,
    rich_markup_mode=None,
)
part_app = typer.Typer(
    help=PART_HELP,
    no_args_is_help=True,
    context_settings=CONTEXT_SETTINGS,
    rich_markup_mode=None,
)

app.add_typer(build_app, name="build")
app.add_typer(part_app, name="part")


def version_callback(value: bool) -> None:
    if value:
        typer.echo(f"pcdeal {__version__}")
        raise typer.Exit()


def help_callback(value: bool) -> None:
    if value:
        print_detailed_help()
        raise typer.Exit()


@app.callback()
def main(
    ctx: typer.Context,
    version: Annotated[
        bool,
        typer.Option("--version", callback=version_callback, is_eager=True, help="Show the application version."),
    ] = False,
    help_requested: Annotated[
        bool,
        typer.Option("--help", "-h", callback=help_callback, is_eager=True, help="Show detailed help."),
    ] = False,
) -> None:
    if ctx.invoked_subcommand is None:
        print_detailed_help()
        raise typer.Exit()
    return None


def print_detailed_help() -> None:
    typer.echo(DETAILED_HELP.strip())


@app.command("init", help="Create the SQLite database tables if they do not already exist.")
def init_database() -> None:
    initialize_database()
    console.print("Database initialized.")


@build_app.command("create", help="Create a new PC build. Prompts for the build name if NAME is omitted.")
def create_build(
    name: Annotated[str | None, typer.Argument(help="Human-readable build name.")] = None,
    budget: Annotated[str | None, typer.Option("--budget", "-b", help="Maximum desired total budget.")] = None,
    currency: Annotated[str, typer.Option("--currency", "-c", help="Default build currency.")] = "EUR",
    region: Annotated[str, typer.Option("--region", "-r", help="Shopping region.")] = "AT",
    description: Annotated[str | None, typer.Option("--description", "-d", help="Optional build description.")] = None,
) -> None:
    name = name or typer.prompt("Build name")
    try:
        with session_scope() as session:
            build = BuildService(session).create_build(
                name=name,
                description=description,
                budget=budget,
                currency=currency,
                region=region,
            )
            console.print(f"Created build: {build.name} ({build.slug})")
    except PcdealError as exc:
        fail(exc)


@build_app.command("list", help="List all saved builds with their IDs, slugs, budgets, currencies, and regions.")
def list_builds() -> None:
    with session_scope() as session:
        builds = BuildService(session).list_builds()
        print_build_list(console, builds)


@build_app.command("show", help="Show one build, its components, and calculated totals.")
def show_build(build: Annotated[str, typer.Argument(help="Build numeric ID or generated slug.")]) -> None:
    try:
        with session_scope() as session:
            service = BuildService(session)
            loaded_build = service.get_build(build)
            totals = service.totals_for_build(loaded_build)
            print_build_detail(console, loaded_build, totals)
    except PcdealError as exc:
        fail(exc)


@build_app.command("edit", help="Edit build metadata such as name, budget, currency, region, or description.")
def edit_build(
    build: Annotated[str, typer.Argument(help="Build numeric ID or generated slug.")],
    name: Annotated[str | None, typer.Option("--name", help="New build name.")] = None,
    budget: Annotated[str | None, typer.Option("--budget", help="New budget.")] = None,
    currency: Annotated[str | None, typer.Option("--currency", help="New currency.")] = None,
    region: Annotated[str | None, typer.Option("--region", help="New region.")] = None,
    description: Annotated[str | None, typer.Option("--description", help="New description.")] = None,
) -> None:
    try:
        with session_scope() as session:
            updated = BuildService(session).update_build(
                build,
                name=name,
                description=description,
                budget=budget,
                currency=currency,
                region=region,
            )
            console.print(f"Updated build: {updated.name} ({updated.slug})")
    except PcdealError as exc:
        fail(exc)


@build_app.command("rename", help="Rename a build and regenerate its slug.")
def rename_build(
    build: Annotated[str, typer.Argument(help="Build numeric ID or generated slug.")],
    name: Annotated[str, typer.Argument(help="New build name.")],
) -> None:
    try:
        with session_scope() as session:
            updated = BuildService(session).rename_build(build, name)
            console.print(f"Renamed build: {updated.name} ({updated.slug})")
    except PcdealError as exc:
        fail(exc)


@build_app.command("delete", help="Delete a build and all components assigned to it.")
def delete_build(
    build: Annotated[str, typer.Argument(help="Build numeric ID or generated slug.")],
    yes: Annotated[bool, typer.Option("--yes", "-y", help="Skip confirmation.")] = False,
) -> None:
    if not yes and not typer.confirm(f"Delete build '{build}' and all components?"):
        raise typer.Exit()

    try:
        with session_scope() as session:
            BuildService(session).delete_build(build)
            console.print(f"Deleted build: {build}")
    except PcdealError as exc:
        fail(exc)


@part_app.command("add", help="Add a component to a build. Prompts for required fields if omitted.")
def add_part(
    build: Annotated[str, typer.Argument(help="Build numeric ID or generated slug.")],
    category: Annotated[str | None, typer.Option("--category", help="Component category.")] = None,
    manufacturer: Annotated[str | None, typer.Option("--manufacturer", help="Product manufacturer.")] = None,
    model: Annotated[str | None, typer.Option("--model", help="Exact product model.")] = None,
    target_price: Annotated[str | None, typer.Option("--target-price", help="Desired purchase price.")] = None,
    maximum_price: Annotated[str | None, typer.Option("--maximum-price", help="Highest acceptable price.")] = None,
    part_number: Annotated[str | None, typer.Option("--part-number", help="Manufacturer part number.")] = None,
    quantity: Annotated[int, typer.Option("--quantity", "-q", help="Required quantity.")] = 1,
    currency: Annotated[str | None, typer.Option("--currency", help="Component currency.")] = None,
    condition: Annotated[str, typer.Option("--condition", help="Accepted condition.")] = "new",
    notes: Annotated[str | None, typer.Option("--notes", help="Additional notes.")] = None,
    search_terms: Annotated[list[str] | None, typer.Option("--search-term", help="Search term. Repeat or comma-separate.")] = None,
    required_terms: Annotated[list[str] | None, typer.Option("--required-term", help="Required term. Repeat or comma-separate.")] = None,
    excluded_terms: Annotated[list[str] | None, typer.Option("--excluded-term", help="Excluded term. Repeat or comma-separate.")] = None,
) -> None:
    category = category or typer.prompt("Category")
    manufacturer = manufacturer or typer.prompt("Manufacturer")
    model = model or typer.prompt("Model")
    target_price = target_price or _prompt_decimal("Target price")
    maximum_price = maximum_price or _prompt_decimal("Maximum price")

    try:
        with session_scope() as session:
            component = ComponentService(session).add_component(
                build_identifier=build,
                category=category,
                manufacturer=manufacturer,
                model=model,
                target_price=target_price,
                maximum_price=maximum_price,
                part_number=part_number,
                quantity=quantity,
                currency=currency,
                condition=condition,
                notes=notes,
                search_terms=search_terms,
                required_terms=required_terms,
                excluded_terms=excluded_terms,
            )
            console.print(f"Added component: {component.manufacturer} {component.model} ({component.slug})")
    except PcdealError as exc:
        fail(exc)


@part_app.command("list", help="List all components assigned to a build.")
def list_parts(build: Annotated[str, typer.Argument(help="Build numeric ID or generated slug.")]) -> None:
    try:
        with session_scope() as session:
            components = ComponentService(session).list_components(build)
            print_component_list(console, components)
    except PcdealError as exc:
        fail(exc)


@part_app.command("show", help="Show all saved fields for one component.")
def show_part(part: Annotated[str, typer.Argument(help="Component numeric ID or generated slug.")]) -> None:
    try:
        with session_scope() as session:
            component = ComponentService(session).get_component(part)
            print_component_detail(console, component)
    except PcdealError as exc:
        fail(exc)


@part_app.command("edit", help="Edit component details, prices, terms, notes, condition, or quantity.")
def edit_part(
    part: Annotated[str, typer.Argument(help="Component numeric ID or generated slug.")],
    category: Annotated[str | None, typer.Option("--category", help="Component category.")] = None,
    manufacturer: Annotated[str | None, typer.Option("--manufacturer", help="Product manufacturer.")] = None,
    model: Annotated[str | None, typer.Option("--model", help="Exact product model.")] = None,
    target_price: Annotated[str | None, typer.Option("--target-price", help="Desired purchase price.")] = None,
    maximum_price: Annotated[str | None, typer.Option("--maximum-price", help="Highest acceptable price.")] = None,
    part_number: Annotated[str | None, typer.Option("--part-number", help="Manufacturer part number.")] = None,
    quantity: Annotated[int | None, typer.Option("--quantity", "-q", help="Required quantity.")] = None,
    currency: Annotated[str | None, typer.Option("--currency", help="Component currency.")] = None,
    condition: Annotated[str | None, typer.Option("--condition", help="Accepted condition.")] = None,
    notes: Annotated[str | None, typer.Option("--notes", help="Additional notes.")] = None,
    search_terms: Annotated[list[str] | None, typer.Option("--search-term", help="Replace search terms.")] = None,
    required_terms: Annotated[list[str] | None, typer.Option("--required-term", help="Replace required terms.")] = None,
    excluded_terms: Annotated[list[str] | None, typer.Option("--excluded-term", help="Replace excluded terms.")] = None,
) -> None:
    try:
        with session_scope() as session:
            component = ComponentService(session).update_component(
                part,
                category=category,
                manufacturer=manufacturer,
                model=model,
                part_number=part_number,
                quantity=quantity,
                target_price=target_price,
                maximum_price=maximum_price,
                currency=currency,
                condition=condition,
                notes=notes,
                search_terms=search_terms,
                required_terms=required_terms,
                excluded_terms=excluded_terms,
            )
            console.print(f"Updated component: {component.manufacturer} {component.model} ({component.slug})")
    except PcdealError as exc:
        fail(exc)


@part_app.command("remove", help="Remove one component from its build.")
def remove_part(
    part: Annotated[str, typer.Argument(help="Component numeric ID or generated slug.")],
    yes: Annotated[bool, typer.Option("--yes", "-y", help="Skip confirmation.")] = False,
) -> None:
    if not yes and not typer.confirm(f"Remove component '{part}'?"):
        raise typer.Exit()

    try:
        with session_scope() as session:
            ComponentService(session).remove_component(part)
            console.print(f"Removed component: {part}")
    except PcdealError as exc:
        fail(exc)


@part_app.command("purchase", help="Mark a component as purchased and record purchase details.")
def purchase_part(
    part: Annotated[str, typer.Argument(help="Component numeric ID or generated slug.")],
    price: Annotated[str | None, typer.Option("--price", "-p", help="Final purchase price.")] = None,
    purchase_date: Annotated[str | None, typer.Option("--date", help="Purchase date in YYYY-MM-DD format.")] = None,
    source: Annotated[str | None, typer.Option("--source", "-s", help="Store or seller.")] = None,
) -> None:
    price = price or _prompt_decimal("Purchase price")
    try:
        with session_scope() as session:
            component = ComponentService(session).mark_purchased(
                part,
                purchase_price=price,
                purchase_date=_parse_date(purchase_date),
                purchase_source=source,
            )
            console.print(f"Marked purchased: {component.manufacturer} {component.model}")
    except PcdealError as exc:
        fail(exc)


@part_app.command("unpurchase", help="Clear purchase details and mark a component as planned again.")
def unpurchase_part(part: Annotated[str, typer.Argument(help="Component numeric ID or generated slug.")]) -> None:
    try:
        with session_scope() as session:
            component = ComponentService(session).unpurchase(part)
            console.print(f"Marked planned: {component.manufacturer} {component.model}")
    except PcdealError as exc:
        fail(exc)


def _prompt_decimal(label: str) -> str:
    while True:
        value = typer.prompt(label)
        try:
            Decimal(value)
            return value
        except Exception:
            console.print("[red]Enter a valid amount.[/red]")


def _parse_date(value: str | None) -> date | None:
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError("Purchase date must use YYYY-MM-DD format.") from exc


def fail(exc: PcdealError) -> None:
    console.print(f"[red]Error:[/red] {exc}")
    raise typer.Exit(1)
