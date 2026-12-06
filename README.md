# MoPyRegtest: A Python enabled simple regression testing framework for Modelica models

**Project status**  
[![Unit tests](https://github.com/pstelzig/mopyregtest/actions/workflows/job-unit-tests.yml/badge.svg?branch=master)](https://github.com/pstelzig/MoPyRegtest/actions/workflows/job-unit-tests.yml)
[![Examples](https://github.com/pstelzig/mopyregtest/actions/workflows/job-examples.yml/badge.svg?branch=master)](https://github.com/pstelzig/MoPyRegtest/actions/workflows/job-examples.yml)
[![Example usage in other repo](https://github.com/pstelzig/mopyregtest/actions/workflows/job-example-for-other-repo.yml/badge.svg?branch=master)](https://github.com/pstelzig/MoPyRegtest/actions/workflows/job-example-for-other-repo.yml)

A lightweight, CI-friendly regression testing framework for [Modelica](https://www.modelica.org/) models, 
wrapped in Python's [`unittest`](https://docs.python.org/3/library/unittest.html) module. 
Uses [OpenModelica](https://www.openmodelica.org/) for model translation and simulation.

**Key features:**
- **Regression testing** — compare simulation results against reference CSV files using configurable metrics and tolerances
- **Success-only testing** — verify that models compile, build, and simulate successfully (useful for unit test models with built-in assertions)
- **Automatic test generation** — generate `unittest` test files for entire Modelica libraries via CLI or Python script
- **CSV comparison** — compare two CSV result files directly from the command line
- **Builtin error metrics or self-defined** -- Builtins: Pointwise time-trajectory distances, $\mathrm{L}^p$ like function space distances, and a funnel-type distance

## Prerequisites
- [Python 3](https://www.python.org/) with [`numpy`](https://numpy.org/) and [`pandas`](https://pandas.pydata.org/)
- [OpenModelica](https://www.openmodelica.org/) (>= 1.13.0) with `omc` on `PATH`

## Installation

```bash
# From PyPI
python3 -m pip install --user mopyregtest

# From source
git clone https://github.com/pstelzig/MoPyRegtest.git
cd MoPyRegtest
python3 -m pip install --user .
```

Verify the CLI: `mopyregtest --help`

> **Tip:** If `mopyregtest` is not found, check that pip's script directory is on your `PATH`.  
> Run `python3 -m pip uninstall mopyregtest` (without confirming) to see where pip installed the executable.

## Quick start

### Regression test (manual)

```python
import mopyregtest

tester = mopyregtest.RegressionTest(
    package_folder="~/.openmodelica/libraries/Modelica 4.1.0+maint.om",
    model_in_package="Modelica.Electrical.Analog.Examples.HeatingRectifier",
    result_folder="./results",
    modelica_version="4.1.0")

tester.compare_result(reference_result="references/HeatingRectifier_res.csv", tol=1e-3)
```

### Success-only test (manual)

```python
tester = mopyregtest.RegressionTest(
    package_folder="~/.openmodelica/libraries/Modelica 4.1.0+maint.om",
    model_in_package="Modelica.Blocks.Examples.Filter",
    result_folder="./results")

tester.check_success()
```

### Auto-generate tests (CLI)

```bash
# Regression tests
mopyregtest generate ./gen_tests MyTest ~/".openmodelica/libraries/Modelica 4.1.0+maint.om/" \
    Modelica.Blocks.Sources.Sine,Modelica.Blocks.Sources.Step

# Success-only tests
mopyregtest generate --mode=success ./gen_tests MySimTest ~/".openmodelica/libraries/Modelica 4.1.0+maint.om/" \
    Modelica.Blocks.Examples.Filter
```

### Compare CSV files (CLI)

```bash
mopyregtest compare --metric=Lp_dist --tol=0.015 --validated-cols=y reference.csv actual.csv
```

## Documentation
For detailed usage, metrics reference, and worked examples see the [documentation](doc/usage.md).  
Runnable examples are in the [examples/](examples/) folder.

## How to Cite

```bibtex
@inproceedings{stelzig2023mopyregtest,
  title={MoPyRegtest: A Python package for continuous integration-friendly regression testing of Modelica libraries},
  author={Stelzig, Philipp Emanuel},
  booktitle={Proceedings of the 15th International Modelica Conference 2023, Aachen, October 9--11},
  series={Link{\"o}ping Electronic Conference Proceedings},
  editor={M{\"u}ller, Dirk and Monti, Antonello and Benigni, Andrea},
  isbn={978-91-8075-505-4},
  issn={1650-3686},  
  pages={43--52},
  year={2023},
  doi={10.3384/ecp20443}
}
```

## License
MIT — see [LICENSE](LICENSE).

## Contributing
Contributions are welcome! Please open an issue or pull request.

## Authors
- [Dr. Philipp Emanuel Stelzig](https://github.com/pstelzig)
