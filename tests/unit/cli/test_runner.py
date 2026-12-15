import configparser
import logging
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest
from click.testing import CliRunner
from pytest_mock import MockFixture

from pyzefir import __version__
from pyzefir.cli.runner import CliRunner as PyzefirCliRunner
from pyzefir.cli.runner import cli_run
from pyzefir.model.exceptions import NetworkValidatorException, NetworkValidatorExceptionGroup
from pyzefir.utils.config_parser import ConfigLoader


def test_dump_config_snapshot(tmp_path: Path) -> None:
    output_path = tmp_path / "output"
    source_input_path = tmp_path / "source_input"
    source_input_path.mkdir()
    (source_input_path / "structure").mkdir()
    (source_input_path / "structure" / "Energy_Types.csv").touch()
    source_config_path = tmp_path / "input.ini"
    source_config = configparser.ConfigParser()
    source_config.read_dict(
        {
            "input": {"input_path": str(source_input_path), "input_format": "xlsx", "scenario": "base"},
            "output": {
                "output_path": str(output_path),
                "sol_dump_path": str(tmp_path / "original.sol"),
                "opt_logs_path": str(tmp_path / "original.log"),
                "csv_dump_path": "snapshot_input",
            },
            "parameters": {
                "year_sample": "old_year.csv",
                "hour_sample": "old_hour.csv",
                "discount_rate": "old_rate.csv",
            },
            "optimization": {"binary_fraction": "false", "ens_penalty_cost": "0"},
            "create": {"n_years": "1", "n_hours": "1", "input_path": str(source_input_path)},
        }
    )
    with open(source_config_path, "w", encoding="utf-8") as config_file:
        source_config.write(config_file)
    runner = object.__new__(PyzefirCliRunner)
    runner._config_path = source_config_path
    runner._config_snapshot_flag = True
    runner.config_params = SimpleNamespace(
        output_path=output_path,
        input_path=source_input_path,
        csv_dump_path=source_input_path,
        year_sample=np.array([0, 1]),
        hour_sample=np.array([0, 2, 4]),
        discount_rate=np.array([0.05, 0.1]),
    )
    runner._logger = Mock()

    runner._dump_config_snapshot(n_hours=6, n_years=2)

    snapshot_path = output_path / "config.ini"
    assert snapshot_path.exists()
    snapshot_config = ConfigLoader(snapshot_path).load()
    assert snapshot_config.input_path == output_path / "snapshot_input"
    assert snapshot_config.input_format == "csv"
    assert snapshot_config.csv_dump_path is None
    assert snapshot_config.output_path == output_path
    assert snapshot_config.sol_dump_path == output_path / "results.sol"
    assert snapshot_config.opt_logs_path == output_path / "opt.log"
    assert np.array_equal(snapshot_config.year_sample, np.array([0, 1]))
    assert np.array_equal(snapshot_config.hour_sample, np.array([0, 2, 4]))
    assert np.array_equal(snapshot_config.discount_rate, np.array([0.05, 0.1]))
    assert (output_path / "snapshot_input" / "structure" / "Energy_Types.csv").is_file()
    parsed_snapshot = configparser.ConfigParser()
    parsed_snapshot.read(snapshot_path)
    assert parsed_snapshot["input"]["input_path"] == "snapshot_input"
    assert parsed_snapshot["output"]["output_path"] == "."
    assert parsed_snapshot["output"]["sol_dump_path"] == "results.sol"
    assert parsed_snapshot["output"]["opt_logs_path"] == "opt.log"
    assert parsed_snapshot["parameters"]["year_sample"] == "year_sample.csv"
    assert parsed_snapshot["parameters"]["hour_sample"] == "hour_sample.csv"
    assert parsed_snapshot["parameters"]["discount_rate"] == "discount_rate.csv"
    assert "create" not in parsed_snapshot


def test_cli_run_passes_config_snapshot_flag_to_runner(
    tmp_path: Path,
    mocker: MockFixture,
) -> None:
    config_path = tmp_path / "config.ini"
    config_path.touch()
    runner_class = mocker.patch("pyzefir.cli.runner.CliRunner")
    result = CliRunner().invoke(cli_run, ["--config", str(config_path), "--config-snapshot"])

    assert result.exit_code == 0
    runner_class.assert_called_once_with(config_path, False, True, False, False)
    runner_class.return_value.run.assert_called_once_with(validate_only=False)


def test_cli_run_passes_validate_flag_to_runner(
    tmp_path: Path,
    mocker: MockFixture,
) -> None:
    config_path = tmp_path / "config.ini"
    config_path.touch()
    runner_class = mocker.patch("pyzefir.cli.runner.CliRunner")
    result = CliRunner().invoke(cli_run, ["--config", str(config_path), "--validate"])

    assert result.exit_code == 0
    runner_class.assert_called_once_with(config_path, False, False, False, False)
    runner_class.return_value.run.assert_called_once_with(validate_only=True)


def test_cli_run_passes_debug_flag_to_runner(
    tmp_path: Path,
    mocker: MockFixture,
) -> None:
    config_path = tmp_path / "config.ini"
    config_path.touch()
    runner_class = mocker.patch("pyzefir.cli.runner.CliRunner")

    result = CliRunner().invoke(cli_run, ["--config", str(config_path), "--debug"])

    assert result.exit_code == 0
    runner_class.assert_called_once_with(config_path, False, False, True, False)
    runner_class.return_value.run.assert_called_once_with(validate_only=False)


def test_cli_run_passes_collect_all_flag_to_runner(
    tmp_path: Path,
    mocker: MockFixture,
) -> None:
    config_path = tmp_path / "config.ini"
    config_path.touch()
    runner_class = mocker.patch("pyzefir.cli.runner.CliRunner")

    result = CliRunner().invoke(cli_run, ["--config", str(config_path), "--validate", "--collect-all"])

    assert result.exit_code == 0
    runner_class.assert_called_once_with(config_path, False, False, False, True)
    runner_class.return_value.run.assert_called_once_with(validate_only=True)


def test_validation_only_uses_collect_all_cli_flag(mocker: MockFixture, tmp_path: Path) -> None:
    runner = object.__new__(PyzefirCliRunner)
    runner.config_params = SimpleNamespace(output_path=tmp_path, log_level=20)
    runner._logger = Mock()
    runner._debug = False
    runner._collect_all = False
    mocker.patch("pyzefir.cli.runner.setup_logging")
    mocker.patch.object(runner, "_log_version_and_branch")
    mocker.patch.object(runner, "_structure_create")
    mocker.patch.object(runner, "_convert_input_data_to_csv")
    create_network = mocker.patch.object(runner, "_create_network_object")
    mocker.patch("pyzefir.cli.runner.tear_down_logger")

    runner._run_validation()

    create_network.assert_called_once_with(
        validation_collect_all=False,
        aggregate_network=False,
        dump_config_snapshot=False,
    )


def test_validation_only_passes_collect_all_cli_flag(mocker: MockFixture, tmp_path: Path) -> None:
    runner = object.__new__(PyzefirCliRunner)
    runner.config_params = SimpleNamespace(output_path=tmp_path, log_level=20)
    runner._logger = Mock()
    runner._debug = False
    runner._collect_all = True
    mocker.patch("pyzefir.cli.runner.setup_logging")
    mocker.patch.object(runner, "_log_version_and_branch")
    mocker.patch.object(runner, "_structure_create")
    mocker.patch.object(runner, "_convert_input_data_to_csv")
    create_network = mocker.patch.object(runner, "_create_network_object")
    mocker.patch("pyzefir.cli.runner.tear_down_logger")

    runner._run_validation()

    create_network.assert_called_once_with(
        validation_collect_all=True,
        aggregate_network=False,
        dump_config_snapshot=False,
    )


@pytest.mark.parametrize("raise_exceptions", (False, True))
def test_global_network_validation_errors_respect_raise_exceptions_configuration(
    mocker: MockFixture, tmp_path: Path, raise_exceptions: bool
) -> None:
    runner = object.__new__(PyzefirCliRunner)
    network = Mock()
    runner.config_params = SimpleNamespace(
        csv_dump_path=tmp_path,
        input_path=tmp_path,
        scenario="scenario",
        network_config={},
        network_validation_raise_exceptions=raise_exceptions,
    )
    runner._logger = Mock()
    mocker.patch("pyzefir.cli.runner.CsvParser").return_value.load_dfs.return_value = {}
    network_creator = mocker.patch("pyzefir.cli.runner.NetworkCreator.create", return_value=network)

    def add_global_validation_error(exception_collector: list[NetworkValidatorException]) -> None:
        exception_collector.append(NetworkValidatorException("global validation error"))

    mocker.patch("pyzefir.cli.runner.NetworkValidator").return_value.validate.side_effect = add_global_validation_error

    if raise_exceptions:
        with pytest.raises(NetworkValidatorExceptionGroup) as error_info:
            runner._create_network_object(
                validation_collect_all=False, aggregate_network=False, dump_config_snapshot=False
            )

        assert str(error_info.value.exceptions[0]) == "global validation error"
        runner._logger.warning.assert_not_called()
    else:
        assert (
            runner._create_network_object(
                validation_collect_all=False, aggregate_network=False, dump_config_snapshot=False
            )
            is network
        )
        assert runner._logger.warning.call_args_list[0].args == (
            "Following warnings occurred while validating the complete network:",
        )
        assert runner._logger.warning.call_args_list[1].args[0] == "%s"
        assert str(runner._logger.warning.call_args_list[1].args[1]) == "global validation error"

    network_creator.assert_called_once()


def test_debug_flag_overrides_configured_log_level(mocker: MockFixture, tmp_path: Path) -> None:
    runner = object.__new__(PyzefirCliRunner)
    runner.config_params = SimpleNamespace(
        output_path=tmp_path,
        log_level=logging.INFO,
    )
    runner._logger = Mock()
    runner._debug = True
    runner._collect_all = False
    setup_logging = mocker.patch("pyzefir.cli.runner.setup_logging")
    mocker.patch.object(runner, "_log_version_and_branch")
    mocker.patch.object(runner, "_structure_create")
    mocker.patch.object(runner, "_convert_input_data_to_csv")
    mocker.patch.object(runner, "_create_network_object")
    mocker.patch.object(runner, "_create_opt_config")
    mocker.patch.object(runner, "_run_optimization")
    mocker.patch.object(runner, "_run_postprocessing")
    mocker.patch("pyzefir.cli.runner.tear_down_logger")

    runner._run()

    setup_logging.assert_called_once_with(log_file_path=tmp_path / "cli.log", level=logging.DEBUG)


def test_log_version_and_branch(mocker: MockFixture) -> None:
    runner = object.__new__(PyzefirCliRunner)
    runner._logger = Mock()
    repo = mocker.Mock()
    repo.head.is_detached = False
    repo.active_branch.name = "main"
    mocker.patch("pyzefir.cli.runner.Repo", return_value=repo)

    runner._log_version_and_branch()

    assert runner._logger.info.call_args_list[0].args == ("PyZefir version: %s", __version__)
    assert runner._logger.info.call_args_list[1].args == ("PyZefir Git branch: %s", "main")
