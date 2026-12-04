# MoPyRegtest Documentation

## Testing modes

MoPyRegtest supports two testing modes:

| Mode | Method | Purpose |
|------|--------|---------|
| **Regression** (default) | `compare_result()` | Compare simulation output against a reference CSV |
| **Success-only** | `check_success()` | Verify that a model compiles, builds, and simulates without error |

MoPyRegtest allows you to define unit tests in code, or have them auto-generate for you. It also supports comparison of Modelica CSV result files directly.

## Manual test definition

A test is an implementation of Python's builtin `unittest.TestCase` that uses `mopyregtest.RegressionTest` inside:

```python
import unittest
import mopyregtest

class TestMyModels(unittest.TestCase):

    def test_heating_rectifier(self):
        tester = mopyregtest.RegressionTest(
            package_folder="~/.openmodelica/libraries/Modelica 4.1.0+maint.om",
            model_in_package="Modelica.Electrical.Analog.Examples.HeatingRectifier",
            result_folder="./results",
            modelica_version="4.1.0")

        # Regression mode: compare against reference
        tester.compare_result(
            reference_result="references/HeatingRectifier_res.csv",
            tol=1e-3)

        tester.cleanup(ask_confirmation=False)

    def test_filter_simulates(self):
        tester = mopyregtest.RegressionTest(
            package_folder="~/.openmodelica/libraries/Modelica 4.1.0+maint.om",
            model_in_package="Modelica.Blocks.Examples.Filter",
            result_folder="./results")

        # Success-only mode: just check it runs
        tester.check_success()

        tester.cleanup(ask_confirmation=False)

if __name__ == '__main__':
    unittest.main()
```

### Constructor parameters

| Parameter | Description |
|-----------|-------------|
| `package_folder` | Path to the Modelica package (directory containing `package.mo`) |
| `model_in_package` | Fully qualified Modelica model name |
| `result_folder` | Directory for simulation output (created automatically) |
| `modelica_version` | Modelica STL version (`"default"`, `"3.2.3"`, `"4.1.0"`, ...) |
| `dependencies` | Optional list of paths to dependent `.mo` files |

### `compare_result()` parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `reference_result` | — | Path to reference CSV file |
| `tol` | `1e-7` | Tolerance for the comparison metric |
| `validated_cols` | `[]` (all) | List of variable names to validate |
| `metric` | `metrics.norm_infty_dist` | Distance function (see [Metrics](#metrics)) |
| `unify_timestamps` | `True` | Align timestamps before comparison |
| `fill_in_method` | `"ffill"` | How to fill missing data: `"ffill"`, `"bfill"`, `"interpolate"` |
| `write_comparison` | `True` | Write a comparison CSV on failure |

## Automatic test generation

Generate `unittest` test files for multiple models at once.

### From the command line

```bash
# Regression tests (default)
mopyregtest generate path/to/gentest/output/folder YourFavRegTestName <package_folder> Model1,Model2,Model3

# With options
mopyregtest generate --metric=Lp_dist --tol=1e-5 path/to/gentest/output/folder YourFavRegTestName <package_folder> Model1,Model2

# Success-only tests
mopyregtest generate --mode=success path/to/gentest/output/folder YourFavSuccessTestName <package_folder> Model1,Model2

# Supply existing references
mopyregtest generate --references Model1:/path/to/ref1.csv,Model2:/path/to/ref2.csv \
    path/to/output/folder YourFavRegTestName <package_folder> Model1,Model2
```

Run `mopyregtest generate --help` for the full option list.

### From a Python script
If you want to generate tests automatically from code, e.g. during an AI assisted automated model generation, you can do this as well. The command line above uses the same `mopyregtest.Generator` class internally.

```python
import mopyregtest

# Regression tests
gen = mopyregtest.Generator(
    package_folder="~/.openmodelica/libraries/Modelica 4.1.0+maint.om",
    models_in_package=["Modelica.Blocks.Sources.Sine", "Modelica.Blocks.Sources.Step"],
    metric=mopyregtest.metrics.abs_dist_ptwise,
    tol=0.12)
gen.generate_tests(test_folder="./gen_tests", test_name="MyTest", test_results_folder="./results")

# Success-only tests
gen = mopyregtest.Generator(
    package_folder="~/.openmodelica/libraries/Modelica 4.1.0+maint.om",
    models_in_package=["Modelica.Blocks.Examples.Filter"],
    mode="success")
gen.generate_tests(test_folder="./gen_tests", test_name="MySimTest", test_results_folder="./results")
```

### Generator parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `package_folder` | — | Path to the Modelica package |
| `models_in_package` | — | List of fully qualified model names |
| `mode` | `"regression"` | `"regression"` or `"success"` |
| `modelica_version` | `"default"` | Modelica STL version |
| `dependencies` | `None` | List of dependent `.mo` file paths |
| `metric` | `norm_infty_dist` | Predefined metric function or string for custom metrics |
| `tol` | `1e-7` | Tolerance |
| `unify_timestamps` | `True` | Align timestamps before comparison |
| `fill_in_method` | `"ffill"` | Fill-in method for missing data |

## CSV comparison (CLI)

Compare two CSV result files directly without running a simulation:

```bash
mopyregtest compare --metric=Lp_dist --tol=0.015 --validated-cols=y \
    --fill-in-method=interpolate reference.csv actual.csv
```

## Metrics

One of the peculiar features of MoPyRegtest is that it allows users employ individual metrics to compare actual simulation results to reference results. There are builtin metrics as well as the option to define own problem-specific metrics in code yourself. 

One can define metrics that compare results pointwise in time, or emply integral-like metrics that compute distances of time-dependent functions.

All metrics operate on Nx2 arrays of `[time, value]` pairs.

### Scalar metrics (return a single distance value)

| Metric | Description |
|--------|-------------|
| `norm_infty_dist(f1, f2)` | $\|\|f_1 - f_2\|\|_\infty$ in $\mathbb{R}^N$ — **default** |
| `norm_p_dist(f1, f2, p=2)` | $\|\|f_1 - f_2\|\|_p$ in $\mathbb{R}^N$ |
| `Lp_dist(f1, f2, p=2)` | $\|\|f_1(\cdot) - f_2(\cdot)\|\|_{\mathrm{L}^p}$ functional norm of difference (piecewise constant approximation) |
| `Linfty_dist(f1, f2)` | $\|\|f_1(\cdot) - f_2(\cdot)\|\|_{\mathrm{L}^\infty}$ functional norm of difference |

### Pointwise metrics (return an Nx2 timeseries of deviations)

| Metric | Description |
|--------|-------------|
| `abs_dist_ptwise(f1, f2)` | Pointwise absolute difference |
| `func_ptwise(f1, f2, dist)` | Apply custom function elementwise |

### Funnel-based comparison (return an Nx2 timeseries of deviations)

| Metric | Description |
|--------|-------------|
| `funnel(f1, f2, xtol, ytol)` | Building a funnel around the reference trajectory and looking for outliers |

The `funnel` error metric uses the notion of a tolerance funnel around the reference data and reports test points outside the funnel by their distance to the funnel. This is in thought very similar to the [pyfunnel](https://github.com/lbl-srg/funnel) project which is used in the [Regression Test Functionality](https://simulationresearch.lbl.gov/modelica/buildingspy/development.html#module-buildingspy.development.regressiontest) of the [BuildingsPy library](https://simulationresearch.lbl.gov/modelica/buildingspy/). It builds a funnel around `f1`'s data points `(t1_0,f1_0), (t1_1,f1_1),...` by putting rectangles around each of the datapoints that extend in y-direction over `[f1_i-ytol, f1_i+ytol]` and in time direction over `[t1_i-xtol, t1_i+xtol]`. In this fashion, the funnel metric is more robust for data with discrete events where reference and simulation data might differ slightly in the event time. If mere pointwise distances are used, jumps at slightly different lead event time to a large deviation in value direction, thus quickly exceeding the error tolerance. This is not a problem for the funnel metric, see [examples/test_metrics_at_events](/examples/test_metrics_at_events/).

**Important:** While the `tol` parameter in `compare_result()` / `compare_csv_files()` for pointwise metrics or scalar metrics is supposed to be a scalar, for the funnel metric it can be a scalar (thus assuming the funnel rectangles to be equally sized in both time-direction and y-direction), or a tuple like `tol=(xtol,ytol)`. Otherwise, the `mopyregtest.metrics.funnel` metric can be used like any other metric.

### Custom metrics

Pass any callable as `metric` to `compare_result()`:

```python
# Lambda
tester.compare_result(..., metric=lambda r_ref, r_act: np.linalg.norm(r_ref[:,1] - r_act[:,1], ord=1))

# functools.partial
tester.compare_result(..., metric=functools.partial(mopyregtest.metrics.Lp_dist, p=2))
```

Custom metrics must accept two Nx2 arrays and return either a scalar or an Nx2 array.

For the `Generator`, custom metrics must be passed as strings:
```python
gen = mopyregtest.Generator(..., metric="lambda r_ref, r_act: np.linalg.norm(r_ref[:,1] - r_act[:,1], ord=np.inf)")
```

## CI integration

MoPyRegtest tests are standard `unittest` tests and work with any CI system. For GitHub Actions with 
OpenModelica, see the [workflow files](/.github/workflows/) in this repository.

The key pattern is:
1. Use an OpenModelica container image
2. Install Python, numpy, pandas, and MoPyRegtest inside the container
3. Run `python3 -m unittest` or execute test scripts directly
