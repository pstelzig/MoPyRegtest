"""
MoPyRegtest: A Python enabled simple regression testing framework for Modelica models.

Copyright (c) Dr. Philipp Emanuel Stelzig, 2019--2023.

MIT License. See the project's LICENSE file.
"""

import numpy as np


def _check_comparability(f1, f2):
    if not f1.shape == f2.shape:
        raise ValueError(f"Shapes of f1 and f2 must match, but is f1.shape={f1.shape} and f2.shape={f2.shape}")

    if not np.allclose(f1[:, 0], f2[:, 0], atol=1e-15, rtol=1e-15):
        raise ValueError(f"The abscissae of f1 and f2 must match but are f1[:,0]={f1[:, 0]} and f2[:,0]={f2[:, 0]}")


def _check_piecewise_func(f):
    x = f[:, 0]
    y = f[:, 1]

    if len(x) != len(y):
        return f"The shapes of x=f[:,0] and y=f[:,1] must match but is len(x)={len(x)} and len(y)={len(y)}."

    if len(x) < 2:
        return "The piecewise constant function definition of f of must have at least two abscissae, i.e. len(f[:,0]) >= 2."

    if not np.array_equal(x, sorted(x)):
        return "The piecewise constant function definition of f requires the abscissae f[:,0] are sorted in ascending order."

    return None


def norm_p(f, p: int = 2):
    _check_piecewise_func(f)

    return np.linalg.norm(f[:, 1], ord=p)


def norm_p_dist(f1, f2, p: int = 2):
    _check_comparability(f1, f2)

    return norm_p(np.vstack((f1[:, 0], f2[:, 1] - f1[:, 1])).transpose(), p)


def norm_infty(f):
    _check_piecewise_func(f)

    return np.linalg.norm(f[:, 1], ord=np.inf)


def norm_infty_dist(f1, f2):
    _check_comparability(f1, f2)

    return norm_infty(np.vstack((f1[:, 0], f2[:, 1] - f1[:, 1])).transpose())


def Lp_norm(f, p: int = 2):
    """
    Computes the :math:`L^p` norm (:math:`1 \leq p < \infty`) of a piecewise constant function :math:`f: [x_0,x_N) \mapsto \mathbb{R}`

    The piecewise function f must be defined as pairs :math:`[(x_0,y_0),\ldots,(x_N,y_N)]` and it is assumed that the
    function is right-continuous. I.e., at the discontinuities :math:`x_i` it is

    :math:`lim_{x\\searrow x_i} f(x) = y_i`

    Note that the value of :math:`y_N` will be ignored in the computation.
    """
    _check_piecewise_func(f)

    x = f[:, 0]
    y = f[:, 1]

    r = 0.0
    for i in range(0, len(x)-1):
        r += (x[i+1] - x[i]) * abs(y[i])**p

    r = r**(1/p)

    return r


def Lp_dist(f1, f2, p: int = 2):
    _check_comparability(f1, f2)

    return Lp_norm(np.vstack((f1[:, 0], f2[:, 1] - f1[:, 1])).transpose(), p)

def Linfty_norm(f):
    """
    Computes the :math:`L^\infty` norm of a piecewise constant function :math:`f: [x_0,x_N) \mapsto \mathbb{R}`

    The piecewise function f must be defined as pairs :math:`[(x_0,y_0),\ldots,(x_N,y_N)]` and it is assumed that the
    function is right-continuous. I.e., at the discontinuities :math:`x_i` it is

    :math:`lim_{x\\searrow x_i} f(x) = y_i`

    Note that the value of :math:`y_N` will be ignored in the computation.
    """
    _check_piecewise_func(f)

    r = norm_infty(f)

    return r


def Linfty_dist(f1, f2):
    _check_comparability(f1, f2)

    return Linfty_norm(np.vstack((f1[:, 0], f2[:, 1] - f1[:, 1])).transpose())


def func_ptwise(f1, f2, dist: callable):
    _check_comparability(f1, f2)

    delta = np.vstack((f1[:, 0], np.vectorize(dist)(f2[:, 1] - f1[:, 1]))).transpose()

    return delta


def abs_dist_ptwise(f1, f2):
    return func_ptwise(f1, f2, np.abs)


def funnel(f1, f2, xtol: float, ytol: float, fill_in_method="ffill"):
    """
    Builds funnel around f1's data points (t1_0,f1_0), (t1_1,f1_1),... Those are rectangles
    around each of the datapoints, and extend in y-direction over [f1_i-ytol, f1_i+ytol] and
    in time direction over [t1_i-xtol, t1_i+xtol]

    It returns the distances w.r.t. this funnel at the time values of f2.
    
    Then for f2's datapoints (t2_0,f2_0), (t2_1,f2_1),..., it is checked if they fall into 
    those rectangles. 
    
    If (t2_j, f2_j) falls into a rectangle of f1 centered at (t1_i, f1_i), 
    then the distance at t2_j is 0 if |f2_j - f1_i| <= ytol, otherwise |f2_j - f1_i| - ytol.
    If it falls into multiple rectangles, then the acceptable range is from the lowest 
    boundary of any of the rectangles up to the highest bound from all those rectangles.

    If (t2_j, f2_j) does not fall into a rectangle of f1, then f1 is interpolated according
    to fill_in_method to have a value at t2_j, and then the returned value is 
    0 if |f2_j - f1_i| <= ytol, otherwise |f2_j - f1_i| - ytol. 

    fill_in_method can be ffill, bfill, interpolate. 
    """
    _check_piecewise_func(f1)
    _check_piecewise_func(f2)

    dist = np.zeros(shape=np.array(f2).shape)

    # Number of datapoints in f1 and f2
    N1 = f1.shape[0]  # i iterates over f1
    N2 = f2.shape[0]  # j iterates over f2

    t1 = f1[:, 0]
    y1 = f1[:, 1]

    t2 = f2[:, 0]
    y2 = f2[:, 1]

    # Dict mapping the data index j of f2 to the indexes i in f1 into whose rectangles t2[j] falls
    hit_rectangles = {j: [i for i in range(0, N1) if abs(t1[i] - t2[j]) <= xtol]  for j in range(0, N2)}

    for j in range(0, N2):
        if hit_rectangles[j]:
            # Timepoint of f2 falls into at least one rectangle around a f1 datapoint
            lower_bound = min([f1[i, 1] - ytol for i in hit_rectangles[j]])
            upper_bound = max([f1[i, 1] + ytol for i in hit_rectangles[j]])
        else:
            # We assume f1 to be interpolated according to fill_in_method
            dist[j,0] = t2[j]

            if fill_in_method == "ffill":
                y1_fill = y1[max(np.searchsorted(t1, t2[j], side="right") - 1, 0)]
            elif fill_in_method == "bfill":
                y1_fill = y1[min(np.searchsorted(t1, t2[j], side="left"), len(t1) - 1)]
            elif fill_in_method == "interpolate":
                y1_fill = np.interp(t2[j], t1, y1)
            else:
                 raise ValueError("Unknown filling method for NaN values")

            lower_bound = y1_fill - ytol
            upper_bound = y1_fill + ytol

        dist[j,0] = t2[j]

        if y2[j] < lower_bound:
            dist[j,1] = lower_bound - y2[j]
        elif y2[j] > upper_bound:
            dist[j,1] = y2[j] - upper_bound
        else:
            dist[j,1] = 0        

    return dist