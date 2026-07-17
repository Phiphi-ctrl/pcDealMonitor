from typer.testing import CliRunner

from pcdeal.cli import app


runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert "pcdeal 0.0.0" in result.output


def test_root_help_includes_detailed_command_and_attribute_reference():
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "PC Deal Monitor (pcdeal)" in result.output
    assert "Build commands:" in result.output
    assert "pcdeal build create [NAME]" in result.output
    assert "pcdeal build delete <build> [--yes]" in result.output
    assert "Build attributes:" in result.output
    assert "created_at" in result.output
    assert "Part commands:" in result.output
    assert "pcdeal part purchase <part> --price AMOUNT" in result.output
    assert "Component attributes:" in result.output
    assert "purchase_source" in result.output
    assert "Component add/edit options:" in result.output
    assert "--required-term TEXT" in result.output
    assert "Build totals shown by `pcdeal build show`:" in result.output
    assert "Not implemented yet:" in result.output


def test_no_args_shows_detailed_help():
    result = runner.invoke(app, [])

    assert result.exit_code == 0
    assert "PC Deal Monitor (pcdeal)" in result.output
    assert "Usage:" in result.output


def test_cli_definition_of_done_workflow(tmp_path):
    db_path = tmp_path / "pcdeal.db"
    env = {"PCDEAL_DB_PATH": str(db_path)}

    result = runner.invoke(
        app,
        ["build", "create", "Main Gaming PC", "--budget", "2200", "--currency", "EUR", "--region", "AT"],
        env=env,
    )
    assert result.exit_code == 0, result.output
    assert "main-gaming-pc" in result.output

    result = runner.invoke(
        app,
        [
            "part",
            "add",
            "main-gaming-pc",
            "--category",
            "cpu",
            "--manufacturer",
            "AMD",
            "--model",
            "Ryzen 7 9800X3D",
            "--target-price",
            "400",
            "--maximum-price",
            "430",
        ],
        env=env,
    )
    assert result.exit_code == 0, result.output

    result = runner.invoke(
        app,
        [
            "part",
            "add",
            "main-gaming-pc",
            "--category",
            "power_supply",
            "--manufacturer",
            "Corsair",
            "--model",
            "RM850e",
            "--target-price",
            "130",
            "--maximum-price",
            "155",
            "--search-term",
            "Corsair RM850e",
            "--required-term",
            "850W",
            "--excluded-term",
            "defective",
        ],
        env=env,
    )
    assert result.exit_code == 0, result.output
    assert "corsair-rm850e" in result.output

    result = runner.invoke(app, ["build", "show", "main-gaming-pc"], env=env)
    assert result.exit_code == 0, result.output
    assert "MAIN GAMING PC" in result.output
    assert "ID" in result.output
    assert "Target total" in result.output
    assert "EUR 530.00" in result.output

    result = runner.invoke(
        app,
        ["part", "purchase", "corsair-rm850e", "--price", "139.90", "--date", "2026-07-17", "--source", "Example Store"],
        env=env,
    )
    assert result.exit_code == 0, result.output

    result = runner.invoke(app, ["build", "show", "main-gaming-pc"], env=env)
    assert result.exit_code == 0, result.output
    assert "Purchased" in result.output
    assert "Purchased total" in result.output
    assert "EUR 139.90" in result.output
    assert "Projected total" in result.output


def test_cli_rejects_invalid_prices(tmp_path):
    db_path = tmp_path / "pcdeal.db"
    env = {"PCDEAL_DB_PATH": str(db_path)}

    result = runner.invoke(app, ["build", "create", "Bad Prices"], env=env)
    assert result.exit_code == 0, result.output

    result = runner.invoke(
        app,
        [
            "part",
            "add",
            "bad-prices",
            "--category",
            "gpu",
            "--manufacturer",
            "NVIDIA",
            "--model",
            "RTX 5070 Ti",
            "--target-price",
            "950",
            "--maximum-price",
            "850",
        ],
        env=env,
    )

    assert result.exit_code == 1
    assert "Maximum price cannot be lower than target price" in result.output


def test_cli_can_remove_part_by_id(tmp_path):
    db_path = tmp_path / "pcdeal.db"
    env = {"PCDEAL_DB_PATH": str(db_path)}

    result = runner.invoke(app, ["build", "create", "ID Remove Test"], env=env)
    assert result.exit_code == 0, result.output

    result = runner.invoke(
        app,
        [
            "part",
            "add",
            "id-remove-test",
            "--category",
            "case_fan",
            "--manufacturer",
            "Jonsbo",
            "--model",
            "ZB-120 ARGB",
            "--target-price",
            "11",
            "--maximum-price",
            "12",
        ],
        env=env,
    )
    assert result.exit_code == 0, result.output

    result = runner.invoke(app, ["part", "list", "1"], env=env)
    assert result.exit_code == 0, result.output
    assert "ZB-120 ARGB" in result.output

    result = runner.invoke(app, ["part", "remove", "1", "--yes"], env=env)
    assert result.exit_code == 0, result.output
    assert "Removed component: 1" in result.output

    result = runner.invoke(app, ["part", "list", "1"], env=env)
    assert result.exit_code == 0, result.output
    assert "ZB-120 ARGB" not in result.output
