import configparser
import logging
import shutil
from pathlib import Path

import click
import numpy as np
import pandas as pd
from git import InvalidGitRepositoryError, NoSuchPathError, Repo

from pyzefir import ROOT_DIR, __version__
from pyzefir.cli.logger import setup_logging, tear_down_logger
from pyzefir.model.exception_formatter import NetworkExceptionFormatter
from pyzefir.model.exceptions import NetworkValidatorException, NetworkValidatorExceptionGroup
from pyzefir.model.network import Network
from pyzefir.model.network_aggregator import NetworkAggregator
from pyzefir.model.network_validator import NetworkValidator
from pyzefir.model.validation_exception_collector import ValidationExceptionCollector
from pyzefir.optimization.exportable_results import ExportableResults
from pyzefir.optimization.input_data import OptimizationInputData
from pyzefir.optimization.linopy.model import LinopyOptimizationModel
from pyzefir.optimization.opt_config import OptConfig
from pyzefir.optimization.results import Results
from pyzefir.parser.csv_parser import CsvParser
from pyzefir.parser.network_creator import NetworkCreator
from pyzefir.postprocessing.results_exporters import (
    CsvExporter,
    FeatherExporter,
    XlsxExporter,
)
from pyzefir.postprocessing.results_handler import ResultsHandler
from pyzefir.structure_creator.cli.cli_wrapper import create_structure
from pyzefir.utils.config_parser import ConfigLoader
from pyzefir.utils.converters.xlsx_to_csv_converter import ExcelToCsvConverter
from pyzefir.utils.git_info_dumper import GitInfoDumper
from pyzefir.utils.path_manager import CsvPathManager


class CliRunner:
    """
    The main responsibilities include:
        - Loading configuration from a file.
        - Running the network creation and optimization process.
        - Handling postprocessing of the results.
        - Managing exceptions and logging cleanup.
    """

    _SNAPSHOT_PARAMETER_NAMES = ("year_sample", "hour_sample", "discount_rate")

    def __init__(
        self,
        config_path: Path,
        hash_commit_dump_flag: bool = False,
        config_snapshot_flag: bool = False,
        debug: bool = False,
        collect_all: bool = False,
    ) -> None:
        """
        Initialize the runner object with a logger.

        Args:
            - config_path (Path): Path to the config file
            - hash_commit_dump_flag (bool): flag to include hash commit
            - config_snapshot_flag (bool): flag to dump a copy of the configuration file
            - debug (bool): flag to enable debug logging
            - collect_all (bool): flag to collect errors from all invalid network elements
        """
        self._config_path = config_path
        self.config_params = ConfigLoader(config_path).load()
        self._logger = logging.getLogger(__name__)
        self._hash_commit_dump_flag = hash_commit_dump_flag
        self._config_snapshot_flag = config_snapshot_flag
        self._debug = debug
        self._collect_all = collect_all

    @property
    def _log_level(self) -> int:
        return logging.DEBUG if self._debug else self.config_params.log_level

    def run(self, validate_only: bool = False) -> None:
        """
        Class runner method. Raises the exception if any error occurs.

        Define the order of running the script.
            1. Set up the logger.
            2. Convert all input files into csv format.
            3. Create the network structure from input file.
            4. Configure the parameters for the optimizer.
            5. Run the optimizer for the network with previously defined parameters.
            6. Run postprocessing of the results and convert them to csv/xlsx files.
            7. Close all the loggers used during running the script.
        """
        try:
            if validate_only:
                self._run_validation()
            else:
                self._run()
        except Exception as exc:
            if validate_only or self.config_params.format_exceptions:
                NetworkExceptionFormatter(exc).format(self._logger)
                exit(1)
            raise

    def _run(self) -> None:
        """Define the order of running the script."""
        setup_logging(
            log_file_path=self.config_params.output_path / "cli.log",
            level=self._log_level,
        )
        self._logger.info("Starting CLI Runner...")
        self._log_version_and_branch()
        self._structure_create()
        self._convert_input_data_to_csv()
        network = self._create_network_object(validation_collect_all=self._collect_all)
        opt_config = self._create_opt_config(network)
        results = self._run_optimization(network, opt_config)
        self._run_postprocessing(results.to_exportable())
        tear_down_logger(self._logger.name)

    def _run_validation(self) -> None:
        """Run input preparation and network validation without optimization."""
        setup_logging(
            log_file_path=self.config_params.output_path / "cli.log",
            level=self._log_level,
        )
        self._logger.info("Starting network validation...")
        self._log_version_and_branch()
        self._structure_create()
        self._convert_input_data_to_csv()
        self._create_network_object(
            validation_collect_all=self._collect_all,
            aggregate_network=False,
            dump_config_snapshot=False,
        )
        self._logger.info("Network validation: Done.")
        tear_down_logger(self._logger.name)

    def _log_version_and_branch(self) -> None:
        """Log the application version and Git branch when repository metadata is available."""
        self._logger.info("PyZefir version: %s", __version__)
        try:
            repo = Repo(ROOT_DIR.parent.parent, search_parent_directories=True)
            branch = repo.active_branch.name if not repo.head.is_detached else repo.head.commit.hexsha
            self._logger.info("PyZefir Git branch: %s", branch)
        except (InvalidGitRepositoryError, NoSuchPathError, TypeError, ValueError):
            self._logger.info("PyZefir Git branch: unavailable")

    def _dump_config_snapshot(self, n_hours: int, n_years: int) -> None:
        """Create a self-contained configuration snapshot in the output directory."""
        if not self._config_snapshot_flag:
            return

        output_path = self.config_params.output_path.resolve()
        source_input_path = (self.config_params.csv_dump_path or self.config_params.input_path).resolve()
        source_config = configparser.ConfigParser()
        source_config.read(self._config_path)
        try:
            snapshot_input_relative_path = source_input_path.relative_to(output_path)
        except ValueError:
            configured_csv_dump_path = source_config.get("output", "csv_dump_path", fallback="")
            snapshot_input_relative_path = (
                Path(configured_csv_dump_path)
                if configured_csv_dump_path and not Path(configured_csv_dump_path).is_absolute()
                else Path(source_input_path.name)
            )
        snapshot_input_path = output_path / snapshot_input_relative_path
        if source_input_path != snapshot_input_path:
            shutil.copytree(source_input_path, snapshot_input_path, dirs_exist_ok=True)

        snapshot_config = source_config
        snapshot_config.optionxform = str  # type: ignore
        snapshot_config["input"]["input_path"] = snapshot_input_relative_path.as_posix()
        snapshot_config["input"]["input_format"] = "csv"
        snapshot_config["output"]["output_path"] = "."
        snapshot_config["output"]["sol_dump_path"] = "results.sol"
        snapshot_config["output"]["opt_logs_path"] = "opt.log"
        snapshot_config["output"].pop("csv_dump_path", None)
        if "gurobi_parameters_path" in snapshot_config["output"]:
            snapshot_config["output"]["gurobi_parameters_path"] = "gurobi_parameters.csv"
        snapshot_config.remove_section("create")
        if not snapshot_config.has_section("parameters"):
            snapshot_config.add_section("parameters")

        parameter_values = {
            "year_sample": self.config_params.year_sample
            if self.config_params.year_sample is not None
            else np.arange(n_years),
            "hour_sample": self.config_params.hour_sample
            if self.config_params.hour_sample is not None
            else np.arange(n_hours),
            "discount_rate": self.config_params.discount_rate
            if self.config_params.discount_rate is not None
            else np.zeros(n_years),
        }
        for parameter_name in self._SNAPSHOT_PARAMETER_NAMES:
            parameter_path = output_path / f"{parameter_name}.csv"
            pd.DataFrame(parameter_values[parameter_name]).to_csv(parameter_path, index=False, header=False)
            snapshot_config["parameters"][parameter_name] = parameter_path.name

        snapshot_config_path = output_path / "config.ini"
        with open(snapshot_config_path, "w", encoding="utf-8") as config_file:
            snapshot_config.write(config_file)
        self._logger.info("Self-contained configuration snapshot saved to %s", snapshot_config_path)

    def _structure_create(self) -> None:
        """
        Triggers the creation of a structure using configuration parameters if both
        `n_hours` and `n_years` are set. Invokes the structure
        creation based on input path.
        """
        if self.config_params.n_hours is not None and self.config_params.n_years is not None:
            self._logger.info("Triggered structure creator to run ... ")
            create_structure(
                input_path=self.config_params.structure_creator_input_path,
                output_path=self.config_params.input_path,
                scenario_name=self.config_params.scenario,
                n_hours=self.config_params.n_hours,
                n_years=self.config_params.n_years,
            )

    def _convert_input_data_to_csv(self) -> None:
        """Convert the input files from xlsx to csv format."""
        if self.config_params.input_format == "xlsx" and self.config_params.csv_dump_path is not None:
            self._logger.info(
                "Converting xlsx input files from %s to csv files, result will be saved to %s...",
                self.config_params.input_path,
                self.config_params.csv_dump_path,
            )
            ExcelToCsvConverter(
                input_files_path=self.config_params.input_path,
                output_files_path=self.config_params.csv_dump_path,
                scenario_path=self.config_params.input_path / "scenarios" / f"{self.config_params.scenario}.xlsx",
            ).convert()

    def _create_network_object(
        self,
        validation_collect_all: bool,
        aggregate_network: bool = True,
        dump_config_snapshot: bool = True,
    ) -> Network:
        """
        Creates and returns a Network object based on CSV input data and configuration
        parameters. The function loads, validates, and aggregates network data.

        Returns:
            - Network: The constructed and validated network object.
        """
        self._logger.info("Loading csv data from %s...", self.config_params.csv_dump_path)
        input_csv_path = self.config_params.csv_dump_path or self.config_params.input_path
        loaded_csv_data = CsvParser(
            path_manager=CsvPathManager(
                dir_path=input_csv_path,
                scenario_name=self.config_params.scenario,
            )
        ).load_dfs()
        config_dict = self.config_params.network_config
        creation_exception_collector = ValidationExceptionCollector()
        network = NetworkCreator.create(
            loaded_csv_data,
            config_dict,
            collect_all=validation_collect_all,
            exception_collector=creation_exception_collector,
        )
        network_validation_exception_collector = ValidationExceptionCollector()
        NetworkValidator(network).validate(network_validation_exception_collector)
        if network_validation_exception_collector:
            if self.config_params.network_validation_raise_exceptions:
                creation_exception_collector.extend(network_validation_exception_collector)
            else:
                self._log_network_validation_warnings(network_validation_exception_collector)
        if creation_exception_collector:
            raise NetworkValidatorExceptionGroup(
                "Following errors occurred while creating and validating the network: ",
                creation_exception_collector,
            )
        if dump_config_snapshot:
            self._dump_config_snapshot(n_hours=network.constants.n_hours, n_years=network.constants.n_years)
        if not aggregate_network:
            return network
        network_aggregator = NetworkAggregator(
            n_years=self.config_params.n_years,
            n_years_aggregation=self.config_params.n_years_aggregation,
            year_sample=self.config_params.year_sample,
            aggregation_method=self.config_params.aggregation_method,
        )
        network_aggregator.aggregate_network(network)
        self.config_params = network_aggregator.aggregate_config_params(config_params=self.config_params)

        return network

    def _log_network_validation_warnings(self, exceptions: list[NetworkValidatorException]) -> None:
        """Report non-fatal whole-network validation errors without stopping the run."""
        self._logger.warning("Following warnings occurred while validating the complete network:")
        for exception in exceptions:
            self._logger.warning("%s", exception)

    def _create_opt_config(self, network: Network) -> OptConfig:
        """
        Sets the parameters used by the optimizer based on network structure and
        configuration settings.

        Args:
            - network (Network): The structure of the network used for optimization.

        Returns:
            - OptConfig: The configuration object used by the optimizer.
        """
        return OptConfig(
            hours=network.constants.n_hours,
            years=network.constants.n_years,
            discount_rate=self.config_params.discount_rate,
            discounted_objective_builders=self.config_params.discounted_objective_builders,
            year_sample=self.config_params.year_sample,
            hour_sample=self.config_params.hour_sample,
            sol_dump_path=self.config_params.sol_dump_path,
            opt_logs_dump_path=self.config_params.opt_logs_path,
            money_scale=self.config_params.money_scale,
            ens=network.constants.ens_penalty_cost,
            use_hourly_scale=self.config_params.use_hourly_scale,
            solver_name=self.config_params.solver,
            solver_settings=self.config_params.solver_settings,
            generator_capacity_cost=network.constants.generator_capacity_cost,
            year_aggregates=self.config_params.year_aggregates,
            output_path=self.config_params.output_path,
            precision=self.config_params.precision,
            fourier_block_length=self.config_params.block_length,
            fourier_correction=self.config_params.correction,
            fourier_relaxation=self.config_params.relaxation,
            fourier_matrix_decimal_precision=self.config_params.matrix_decimal_precision,
            fourier_decimal_precision=self.config_params.decimal_precision,
            fourier_diversification=self.config_params.diversification,
            fourier_dynamic_form=self.config_params.dynamic_form,
            clifford_block_length=self.config_params.c_block_length,
            clifford_correction=self.config_params.c_correction,
            clifford_extra_correction=self.config_params.c_extra_correction,
            clifford_relaxation=self.config_params.c_relaxation,
            clifford_matrix_decimal_precision=self.config_params.c_matrix_decimal_precision,
            clifford_decimal_precision=self.config_params.c_decimal_precision,
            clifford_diversification=self.config_params.c_diversification,
            clifford_extended=self.config_params.c_extended,
            clifford_extra_extended=self.config_params.c_extra_extended,
            clifford_dynamic_form=self.config_params.c_dynamic_form,
            clifford_extra_reflection=self.config_params.c_extra_reflection,
        )

    def _run_optimization(self, network: Network, opt_config: OptConfig) -> Results:
        """
        Performs the optimization of the model using the provided network and optimization
        configuration.

        Args:
            - network (Network): The structure of the network used in the optimization.
            - opt_config (OptConfig): Parameters used by the optimization engine.

        Returns:
            - Results: The results generated by the optimization engine.
        """
        engine = LinopyOptimizationModel()
        self._logger.info("Building optimization model...")
        engine.build(OptimizationInputData(network, opt_config))
        self._logger.info(f"Saving model as LP to {self.config_params.output_path / 'model.lp'}")
        engine.model.to_file(self.config_params.output_path / "model.lp")
        self._logger.info("Running optimization...")
        engine.optimize()
        if self.config_params.gurobi_parameters_path:
            parameters_series = engine.gurobi_solver_params_to_series()
            parameters_series.to_csv(self.config_params.gurobi_parameters_path)
            self._logger.info("Gurobi solver parameters has been saved ...")
        return engine.results

    def _run_postprocessing(self, results: ExportableResults) -> None:
        """
        Saves the optimization results in CSV format and optionally in XLSX or Feather
        format based on the configuration.

        Args:
            - results (ExportableResults): The results of the optimization engine.
        """
        handler = ResultsHandler(CsvExporter())
        self._logger.info(
            "Saving *.csv results to %s...",
            self.config_params.output_path,
        )
        handler.export_results(self.config_params.output_path / "csv", results)
        self._logger.info("Csv results saved.")
        if self.config_params.xlsx_results:
            self._logger.info("Saving *.xlsx results to %s...", self.config_params.output_path)
            handler.exporter = XlsxExporter()
            handler.export_results(self.config_params.output_path / "xlsx", results)
            self._logger.info("Xlsx results saved.")
        elif self.config_params.feather_results:
            self._logger.info("Saving *feather results to %s...", self.config_params.output_path)
            handler.exporter = FeatherExporter()
            handler.export_results(self.config_params.output_path / "feather", results)
        self._logger.info("Writing file with git information...")
        if self._hash_commit_dump_flag:
            git_info_dumper = GitInfoDumper(ROOT_DIR.parent.parent)
            git_info_dumper.dump_git_info(
                path=self.config_params.output_path,
                write_when_repo_unavailable=True,
            )


@click.command()
@click.option(
    "-c",
    "--config",
    type=click.Path(exists=True),
    required=True,
    help="Path to *.ini file.",
)
@click.option(
    "-hcd",
    "--hash-commit-dump",
    is_flag=True,
    default=False,
    help="Flag to include hash commit information. (only in development mode)",
)
@click.option(
    "--config-snapshot/--no-config-snapshot",
    default=False,
    help="Create a self-contained configuration snapshot in the output directory.",
)
@click.option(
    "--validate",
    "validate_only",
    is_flag=True,
    default=False,
    help="Validate the input network and report all validation errors without running optimization.",
)
@click.option(
    "--collect-all",
    "collect_all",
    is_flag=True,
    default=False,
    help="Collect errors from all invalid network elements instead of stopping after the first error.",
)
@click.option(
    "--debug",
    is_flag=True,
    default=False,
    help="Enable DEBUG-level logging for the console and cli.log.",
)
def cli_run(
    config: str,
    hash_commit_dump: bool,
    config_snapshot: bool,
    validate_only: bool,
    collect_all: bool,
    debug: bool,
) -> None:
    """
    Runs the script using the provided configuration file.

    Args:
        - config (str): Path to the *.ini file.
        - hash_commit_dump (bool): Flag to include hash commit information.
        - config_snapshot (bool): Flag to create a self-contained configuration snapshot in the output directory.
        - validate_only (bool): Flag to validate the input network without optimization.
        - collect_all (bool): Flag to collect errors from all invalid network elements.
        - debug (bool): Flag to enable debug logging.
    """
    CliRunner(Path(config), hash_commit_dump, config_snapshot, debug, collect_all).run(validate_only=validate_only)
