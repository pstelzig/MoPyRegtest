"""
Example of how to use MoPyRegtest to perform regression tests on discrete-continuous
results at events using the funnel metric compared to pointwise metrics. 

MIT License. See the project's LICENSE file.

(c) Dr. Philipp Emanuel Stelzig, 2024.
"""

# Preparing the dependencies ##################################################
# Essential
import unittest

# For convenience in handling paths
import pathlib
import platform
import mopyregtest
import sys

# Setup the test data #########################################################
# Example here for an Ubuntu environment with OpenModelica
# installed like in https://openmodelica.org/download/download-linux
# and using the default OpenModelica package manager

this_folder = pathlib.Path(__file__).absolute().parent
package_folder = this_folder / "EventModels"
result_folder = this_folder / "results"

# Where to find reference results for this test
reference_folder = this_folder / "references"


# Define the test #############################################################
class TestMetricsAtEvents(unittest.TestCase):

    # Example that shows that pointwise metrics often fail at events
    def test_pointwise_metric_fail1(self):
        tester = mopyregtest.RegressionTest(package_folder=package_folder,
                                            model_in_package="EventModels.PulsedSine",
                                            result_folder=result_folder,
                                            modelica_version="4.1.0",
                                            dependencies=None)

        # Comparing results with default metric
        self.assertRaises(AssertionError, tester.compare_result,
                          reference_result=str(reference_folder / "PulsedSineShiftedPulse_res.csv"),
                          validated_cols=["pulsedSignal.y"], metric=mopyregtest.metrics.norm_infty_dist, tol=1e-5, fill_in_method="ffill",
                          write_comparison=False)

        # Deletes result_folder after it has been created. Leave out if you feel uncomfortable with auto-deletion!
        #tester.cleanup()

        return


    # Example 1 that shows that funnel needs right tolerances to work: Fails around event
    def test_funnel_metric_fail1(self):
        tester = mopyregtest.RegressionTest(package_folder=package_folder,
                                            model_in_package="EventModels.PulsedSine",
                                            result_folder=result_folder,
                                            modelica_version="4.1.0",
                                            dependencies=None)

        # Comparing results with default metric
        self.assertRaises(AssertionError, tester.compare_result,
                          reference_result=str(reference_folder / "PulsedSineShiftedPulse_res.csv"),
                          validated_cols=["pulsedSignal.y"], metric=mopyregtest.metrics.funnel, unify_timestamps=False, tol=(1e-2,1e-5), fill_in_method="ffill",
                          write_comparison=False)

        # Deletes result_folder after it has been created. Leave out if you feel uncomfortable with auto-deletion!
        #tester.cleanup()

        return


    # Example 2 that shows that funnel needs right tolerances to work: Got xtol right around events, still fails in ytol. Look at comparison result file
    def test_funnel_metric_fail2(self):
        tester = mopyregtest.RegressionTest(package_folder=package_folder,
                                            model_in_package="EventModels.PulsedSine",
                                            result_folder=result_folder,
                                            modelica_version="4.1.0",
                                            dependencies=None)

        # Comparing results with default metric
        self.assertRaises(AssertionError, tester.compare_result,
                          reference_result=str(reference_folder / "PulsedSineShiftedPulse_res.csv"),
                          validated_cols=["pulsedSignal.y"], metric=mopyregtest.metrics.funnel, unify_timestamps=False, tol=(0.02,1e-5), fill_in_method="ffill",
                          write_comparison=True)
        self.assertTrue(
            (result_folder / "EventModels.PulsedSine_res_comparison.csv").exists())

        # Deletes result_folder after it has been created. Leave out if you feel uncomfortable with auto-deletion!
        #tester.cleanup()

        return

    # Example that shows that funnel with right toleranes works at events: Got xtol right around events, and ytol as well
    def test_funnel_metric_pass(self):
        tester = mopyregtest.RegressionTest(package_folder=package_folder,
                                            model_in_package="EventModels.PulsedSine",
                                            result_folder=result_folder,
                                            modelica_version="4.1.0",
                                            dependencies=None)

        # Comparing results with default metric
        tester.compare_result(reference_result=str(reference_folder / "PulsedSineShiftedPulse_res.csv"),
                              validated_cols=["pulsedSignal.y"], metric=mopyregtest.metrics.funnel, unify_timestamps=False, tol=(0.02,3e-3), fill_in_method="ffill",
                              write_comparison=True)

        # Deletes result_folder after it has been created. Leave out if you feel uncomfortable with auto-deletion!
        #tester.cleanup()

        return


if __name__ == '__main__':
    unittest.main()
