import unittest
import numpy as np
import mopyregtest

class TestMetrics(unittest.TestCase):
    def test_Lp_norm(self):
        f = np.array([[0, 1],
                      [1, 2],
                      [3, -3],
                      [10, -5]])

        p = 2
        self.assertAlmostEqual(mopyregtest.metrics.Lp_norm(f), ((1-0) * 1**p + (3-1) * 2**p + (10-3) * 3**p)**(1/p))

        p = 3
        self.assertAlmostEqual(mopyregtest.metrics.Lp_norm(f, p), ((1-0) * 1**p + (3-1) * 2**p + (10-3) * 3**p)**(1/p))

        p = 1
        self.assertAlmostEqual(mopyregtest.metrics.Lp_norm(f, p), ((1-0) * 1**p + (3-1) * 2**p + (10-3) * 3**p)**(1/p))

    def test_Lp_dist(self):
        f1 = np.array([[0, 1],
                       [1, 2],
                       [3, -3],
                       [10, -5]])

        f2 = np.array([[0, 7],
                       [1, -2],
                       [3, 5],
                       [10, 2]])

        f3 = np.array([[0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        f4 = np.array([[-1, 1],
                       [0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        p = 2
        self.assertAlmostEqual(mopyregtest.metrics.Lp_dist(f1, f2), ((1-0) * 6**p + (3-1) * 4**p + (10-3) * 8**p)**(1/p))

        p = 3
        self.assertAlmostEqual(mopyregtest.metrics.Lp_dist(f1, f2, p), ((1-0) * 6**p + (3-1) * 4**p + (10-3) * 8**p)**(1/p))

        p = 2
        self.assertRaises(ValueError, mopyregtest.metrics.Lp_dist, f1=f1, f2=f3, p=p)

        p = 2
        self.assertRaises(ValueError, mopyregtest.metrics.Lp_dist, f1=f1, f2=f4, p=p)

    def test_Linfty_norm(self):
        f = np.array([[0, 1],
                      [1, 2],
                      [3, -3],
                      [10, -5]])

        self.assertAlmostEqual(mopyregtest.metrics.Linfty_norm(f), 5)

    def test_Linfty_dist(self):
        f1 = np.array([[0, 1],
                       [1, 2],
                       [3, -3],
                       [10, -5]])

        f2 = np.array([[0, 7],
                       [1, -2],
                       [3, 5],
                       [10, 2]])

        f3 = np.array([[0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        f4 = np.array([[-1, 1],
                       [0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        self.assertAlmostEqual(mopyregtest.metrics.Linfty_dist(f1, f2), 8)

        self.assertRaises(ValueError, mopyregtest.metrics.Linfty_dist, f1=f1, f2=f3)

        self.assertRaises(ValueError, mopyregtest.metrics.Linfty_dist, f1=f1, f2=f4)

    def test_norm_p_dist(self):
        f1 = np.array([[0, 1],
                       [1, 2],
                       [3, -3],
                       [10, -5]])

        f2 = np.array([[0, 7],
                       [1, -2],
                       [3, 5],
                       [10, 2]])

        f3 = np.array([[0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        f4 = np.array([[-1, 1],
                       [0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        p = 2
        self.assertAlmostEqual(mopyregtest.metrics.norm_p_dist(f1, f2),
                               (6 ** p + 4 ** p + 8 ** p + 7 ** p)**(1/p))

        p = 3
        self.assertAlmostEqual(mopyregtest.metrics.norm_p_dist(f1, f2, p),
                               (6 ** p + 4 ** p + 8 ** p + 7 ** p)**(1/p))

        p = 2
        self.assertRaises(ValueError, mopyregtest.metrics.norm_p_dist, f1=f1, f2=f3, p=p)

        p = 2
        self.assertRaises(ValueError, mopyregtest.metrics.norm_p_dist, f1=f1, f2=f4, p=p)

    def test_norm_infty_dist(self):
        f1 = np.array([[0, 1],
                       [1, 2],
                       [3, -3],
                       [10, -5]])

        f2 = np.array([[0, 7],
                       [1, -2],
                       [3, 5],
                       [10, 2]])

        f3 = np.array([[0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        f4 = np.array([[-1, 1],
                       [0, 1],
                       [2, 2],
                       [3, -3],
                       [10, -5]])

        self.assertAlmostEqual(mopyregtest.metrics.norm_infty_dist(f1, f2), 8)

        self.assertRaises(ValueError, mopyregtest.metrics.norm_infty_dist, f1=f1, f2=f3)

        self.assertRaises(ValueError, mopyregtest.metrics.norm_infty_dist, f1=f1, f2=f4)

    def test_funnel_inside_and_outside_rectangle(self):
        f1 = np.array([[0.0, 0.0],
                       [1.0, 0.0],
                       [2.0, 1.0],
                       [3.0, 1.0]])

        # Points of f2 at times that coincide with f1 (inside the time window), incl. on the value boundary
        f2 = np.array([[0.0, 0.05],
                       [1.0, -0.1],
                       [2.0, 1.5],
                       [3.0, 0.0]])

        dist = mopyregtest.metrics.funnel(f1, f2, xtol=0.1, ytol=0.1)

        self.assertEqual(dist.shape, f2.shape)
        np.testing.assert_array_equal(dist[:, 0], f2[:, 0])
        np.testing.assert_allclose(dist[:, 1], [0.0, 0.0, 0.4, 0.9], atol=1e-12)

    def test_funnel_multiple_rectangles(self):
        f1 = np.array([[0.0, 0.0],
                       [1.0, 1.0]])

        # t=0.5 lies on the time boundary of both rectangles, so the accepted range is [-ytol, 1+ytol]
        f2 = np.array([[0.5, 0.6],
                       [0.5, 1.5],
                       [0.5, -0.5]])

        dist = mopyregtest.metrics.funnel(f1, f2, xtol=0.5, ytol=0.1)

        np.testing.assert_allclose(dist[:, 1], [0.0, 0.4, 0.4], atol=1e-12)

    def test_funnel_fill_in_methods(self):
        f1 = np.array([[0.0, 0.0],
                       [1.0, 0.0],
                       [2.0, 1.0],
                       [3.0, 1.0]])

        # t=1.5 is not within xtol of any f1 timestamp, so f1 is filled in there
        f2 = np.array([[0.0,   0.0],
                       [1.5, -0.05],
                       [3.0,   1.0]])

        expected = {"ffill": 0.0,         # f1(1.5) = 0
                    "bfill": 0.95,        # f1(1.5) = 1
                    "interpolate": 0.45}  # f1(1.5) = 0.5

        for method, exp in expected.items():
            with self.subTest(fill_in_method=method):
                dist = mopyregtest.metrics.funnel(f1, f2, xtol=0.1, ytol=0.1, fill_in_method=method)
                np.testing.assert_allclose(dist[:, 1], [0.0, exp, 0.0], atol=1e-12)

    def test_funnel_outside_time_range_of_f1(self):
        f1 = np.array([[0.0, 0.0],
                       [1.0, 0.0],
                       [2.0, 1.0],
                       [3.0, 1.0]])

        # Outside the time range of f1 the first/last value of f1 is used
        f2 = np.array([[-1.0,  0.0],
                       [4.0, 1.13]])

        for method in ["ffill", "bfill", "interpolate"]:
            with self.subTest(fill_in_method=method):
                dist = mopyregtest.metrics.funnel(f1, f2, xtol=0.1, ytol=0.1, fill_in_method=method)
                np.testing.assert_allclose(dist[:, 1], [0.0, 0.03], atol=1e-12)

    def test_funnel_unknown_fill_in_method(self):
        f1 = np.array([[0.0, 0.0],
                       [1.0, 0.0]])
        f2 = np.array([[0.5, 0.0],
                       [0.75, 0.0]])

        self.assertRaises(ValueError, mopyregtest.metrics.funnel, f1=f1, f2=f2, xtol=0.1, ytol=0.1,
                          fill_in_method="unknown")


if __name__ == '__main__':
    unittest.main()
