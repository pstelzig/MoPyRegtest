import unittest
import pathlib
import os
import tempfile
import pandas as pd
import mopyregtest

this_folder = pathlib.Path(__file__).absolute().parent

class TestCompareResults(unittest.TestCase):
    def test_time_col_ignored(self):
        """
        Validates that time as a validated column is ignored in the result comparison
        """

        self.assertRaises(ValueError, mopyregtest.RegressionTest.compare_csv_files,
                          reference_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv",
                          simulation_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv",
                          validated_cols=["time"])

    def test_disjoint_cols(self):
        """
        Validate that test of two CSV result files that have no common result variable besides time fails
        """
        self.assertRaises(ValueError, mopyregtest.RegressionTest.compare_csv_files,
                          reference_result=this_folder / "../examples/test_Modelica_Electrical_Analog_Examples/references/Modelica.Electrical.Analog.Examples.CharacteristicIdealDiodes_res.csv",
                          simulation_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv")
        return

    def test_validated_cols_not_contained1(self):
        """
        Validate that comparison fails if not all elements of validated cols are contained in both reference and actual
        result.
        """

        self.assertRaises(ValueError, mopyregtest.RegressionTest.compare_csv_files,
                          reference_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv",
                          simulation_result=this_folder / "../examples/test_user_defined_metrics/references/SineNoisy_res.csv",
                          validated_cols=["y", "not_present_var"])
        return

    def test_validated_cols_not_contained2(self):
        """
        Validate that comparison fails if not all elements of validated cols are contained in both reference and actual
        result. Case: Column not contained in reference_result.
        """

        self.assertRaises(ValueError, mopyregtest.RegressionTest.compare_csv_files,
                          reference_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv",
                          simulation_result=this_folder / "../examples/test_user_defined_metrics/references/SineNoisy_res.csv",
                          validated_cols=["y", "uniformNoise.y"])
        return

    def test_validated_cols_not_contained3(self):
        """
        Validate that comparison fails if not all elements of validated cols are contained in both reference and actual
        result. Case: Column not contained in simulation_result.
        """

        self.assertRaises(ValueError, mopyregtest.RegressionTest.compare_csv_files,
                          reference_result=this_folder / "../examples/test_user_defined_metrics/references/SineNoisy_res.csv",
                          simulation_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv",
                          validated_cols=["y", "uniformNoise.y"])
        return

    def test_write_comparison_timeseries1(self):
        """
        Validate that writing a comparison timeseries on failed tests can be switched off using the write_comparison
        argument.
        """

        compare_file_path = (this_folder / "../examples/test_user_defined_metrics/references/Sine_res_comparison.csv")

        if compare_file_path.exists():
            os.remove(compare_file_path)

        self.assertRaises(AssertionError, mopyregtest.RegressionTest.compare_csv_files,
                          reference_result=this_folder / "../examples/test_user_defined_metrics/references/SineNoisy_res.csv",
                          simulation_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv",
                          tol=1e-5,
                          validated_cols=["y"],
                          write_comparison=False)
        self.assertFalse(compare_file_path.exists())

        return

    def test_write_comparison_timeseries2(self):
        """
        Validate that a comparison timeseries is written on a failed test by default.
        """

        compare_file_path = (this_folder / "../examples/test_user_defined_metrics/references/Sine_res_comparison.csv")

        if compare_file_path.exists():
            os.remove(compare_file_path)

        self.assertRaises(AssertionError, mopyregtest.RegressionTest.compare_csv_files,
                          reference_result=this_folder / "../examples/test_user_defined_metrics/references/SineNoisy_res.csv",
                          simulation_result=this_folder / "../examples/test_user_defined_metrics/references/Sine_res.csv",
                          tol=1e-5,
                          validated_cols=["y"])
        self.assertTrue(compare_file_path.exists())

        return

    def _write_step_csvs(self, folder, sim_y_at_edge):
        ref = pd.DataFrame({"time": [0.0, 1.0, 2.0, 3.0], "y": [0.0, 0.0, 1.0, 1.0]})
        sim = pd.DataFrame({"time": [0.0, 1.5, 3.0], "y": [0.0, sim_y_at_edge, 1.0]})

        ref_path = pathlib.Path(folder) / "ref.csv"
        sim_path = pathlib.Path(folder) / "sim.csv"
        ref.to_csv(ref_path, index=False)
        sim.to_csv(sim_path, index=False)

        return ref_path, sim_path

    def test_funnel(self):
        """
        Validate compare_csv_files with metrics.funnel for results with different timestamps: Passes if the actual
        result stays inside the funnel, fails if it leaves it.
        """
        with tempfile.TemporaryDirectory() as tmp:
            # Sim has its edge at t=1.5, i.e. within xtol=0.5 of both reference datapoints t=1 and t=2
            ref_path, sim_path = self._write_step_csvs(tmp, sim_y_at_edge=1.0)
            mopyregtest.RegressionTest.compare_csv_files(ref_path, sim_path, tol=(0.5, 0.01),
                                                         metric=mopyregtest.metrics.funnel,
                                                         unify_timestamps=False, write_comparison=False)

            # A scalar tol is used as both xtol and ytol
            mopyregtest.RegressionTest.compare_csv_files(ref_path, sim_path, tol=0.5,
                                                         metric=mopyregtest.metrics.funnel,
                                                         unify_timestamps=False, write_comparison=False)

            # Value 2.0 is outside the funnel [-0.01, 1.01] around the reference
            ref_path, sim_path = self._write_step_csvs(tmp, sim_y_at_edge=2.0)
            self.assertRaises(AssertionError, mopyregtest.RegressionTest.compare_csv_files,
                              reference_result=ref_path, simulation_result=sim_path, tol=(0.5, 0.01),
                              metric=mopyregtest.metrics.funnel, unify_timestamps=False, write_comparison=False)

    def test_funnel_invalid_arguments(self):
        """
        Validate that metrics.funnel cannot be combined with unify_timestamps and that a tuple valued tol is
        only accepted together with metrics.funnel.
        """
        with tempfile.TemporaryDirectory() as tmp:
            ref_path, sim_path = self._write_step_csvs(tmp, sim_y_at_edge=1.0)

            self.assertRaises(ValueError, mopyregtest.RegressionTest.compare_csv_files,
                              reference_result=ref_path, simulation_result=sim_path, tol=(0.5, 0.01),
                              metric=mopyregtest.metrics.funnel, unify_timestamps=True)

            self.assertRaises(ValueError, mopyregtest.RegressionTest.compare_csv_files,
                              reference_result=ref_path, simulation_result=sim_path, tol=(0.5, 0.01),
                              metric=mopyregtest.metrics.norm_infty_dist)


if __name__ == '__main__':
    unittest.main()
