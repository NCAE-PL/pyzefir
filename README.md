# PyZefir

## 📖 Description

Short description of the project.

Pyzefir is used to build and configure a specific class of mathematical optimization models that represent a given 
energy system. This System is clearly defined by identifying sources, transmission infrastructure and energy customers. 
The processes provided in the model are the acquisition, transfer and processing of various types of energy to meet 
the needs of consumers.

In the model, we distinguish between the supply side (energy sources) and the demand side (energy consumers). 
The key relationship that must occur in the model is the balance relation, which assumes that in each analyzed hour the 
volume of energy supplied to customers is equal to their energy demand.

The tool aims to find the solution of the optimization by determining how – with the given scenario 
assumptions – the technological structure of the given energy system will change over the next years. 
Subjects to optimize are the total cost of maintenance (operating costs), modernization (investment costs) 
and operation (variable costs) of a given energy system.

The elements of the energy system represented in the tool are energy carriers, energy sources, energy storage facilities, 
transmission infrastructure elements and energy consumers.

# 🚀 Installation

## Standard

Install repository from global pip index
```bash
pip install pyzefir
```

# ⚙️ Usage

## Creating project environment

You can create virtual environment using following commands :

```bash
# Create and source virtual Environment
python -m venv .venv
source .venv/bin/active

# Install all requirements and dependencies
pip install .
pip install .[dev]

# Init pre-commit hook
pre-commit install
```

## Preparation of input data
Run input structure creator
```bash
structure-creator --help

Usage: structure-creator [OPTIONS]
Options:
  -i, --input_path PATH     Input data for the creator.  [required]
  -o, --output_path PATH    Path to dump the results.  [required]
  -s, --scenario_name TEXT  Name of the scenario.  [required]
  -h, --n_hours INTEGER     N_HOURS constant.
  -y, --n_years INTEGER     N_YEARS constant.
  --help                    Show this message and exit.
```
#### E.g.

```bash
structure-creator -i pyzefir\resources\structure_creator_resources -o pyzefir\results -s base_scenario -h 8760 -y 20
```


## Simulation run

1. Prepare `config.ini` file (look at `config_example.ini` file in project directory)

:information_source: The section `create` of `config.ini` file is used for `structure creator` only, so if you're not going
to use `structure-creator` do not add the section.

2. Run `pyzefir`
```bash
pyzefir --help

Options:
  -c, --config PATH         Path to *.ini file.  [required]
  -hcd, --hash-commit-dump  Flag to include hash commit information. (only in
                            development mode)
  --config-snapshot / --no-config-snapshot
                             Create a self-contained configuration snapshot
                             in the output directory.
  --validate                Validate the input network and report all
                              validation errors without running optimization.
  --collect-all             Collect errors from all invalid network elements
                              instead of stopping after the first error.
  --debug                   Enable DEBUG-level logging for the console and
                              cli.log.
  --help                    Show this message and exit.
```

#### Examples

```bash
pyzefir -c pyzefir/config_basic.ini
pyzefir -c pyzefir/config_basic.ini --hash-commit-dump
pyzefir -c pyzefir/config_basic.ini --config-snapshot
pyzefir -c pyzefir/config_basic.ini --validate
pyzefir -c pyzefir/config_basic.ini --validate --collect-all
pyzefir -c pyzefir/config_basic.ini --validate --debug
```

### CLI options

- `--hash-commit-dump` writes `<output_path>/git_info.txt` with the PyZefir version, Git commit SHA, commit author, and
  Git diff. It is intended for development runs; if repository information is unavailable, the file records that fact.
- `--config-snapshot` is disabled by default. When enabled, PyZefir creates a self-contained snapshot in
  `<output_path>`: `config.ini`, `year_sample.csv`, `hour_sample.csv`, `discount_rate.csv`, and the CSV dump directory
  configured by `csv_dump_path`. The generated `config.ini` uses relative paths, `input_format = csv`, and
  `output_path = .`, so the output directory can be moved and used to run PyZefir again without references to the
  original input location.
- `--validate` prepares the input and validates the network without running optimization or postprocessing.
- `--collect-all` collects creation errors from all invalid elements. Without this option, PyZefir stops after the first
  invalid element.
- `--debug` enables `DEBUG`-level logging for both the console and `<output_path>/cli.log`. It overrides the
  `log_level` configured in `config.ini`.

### Validation configuration

`network_validation_raise_exceptions` controls how findings from the final whole-network validation stage are handled. It
defaults to `false`: the validation still runs, findings are logged as warnings, and execution continues. Set it to
`true` to report the findings as errors and stop the run.

---


## 📚 Documentation

Project documentation is available here:

- 📖 Documentation: `docs/` 

---

## 📝 Changelog

All notable changes are documented in:

- 📄 CHANGELOG: `CHANGELOG.md`

---

## 🤝 Contributing

See contribution guidelines:

- 👉 `CONTRIBUTING.md`

---

## 🔒 License

This project is licensed under the **MIT License**.

**Copyright (c) 2023-2025 Narodowe Centrum Badań Jądrowych**

**Copyright (c) 2025-2026 Narodowe Centrum Analiz Energetycznych**

---

## 🏢 Ownership

This repository and its contents are owned, developed and maintained by **Narodowe Centrum Analiz Energetycznych  (NCAE)**.

---

## 📬 Contact

For questions or support, contact the maintainers or open an issue.