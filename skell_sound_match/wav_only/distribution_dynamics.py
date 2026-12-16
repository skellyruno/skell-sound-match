"""Offline level-conditioned tone fitting from unpaired training recordings.

The replay model uses the existing delayed, smoothed band-gain processor.
Only active spectral and level distributions inform this fit. Recordings used
to choose strength and inspect final error must be supplied separately.
"""
import numpy as np
from scipy import optimize
from . import cross_take_features98 as features
from . import dynamic_band


def fit_level_tone(source, reference, *, max_nfev=18, edges=None):
    source = dynamic_band.audio(source)
    reference = dynamic_band.audio(reference)
    if min(len(source), len(reference)) < features.SR:
        raise ValueError("At least one second of training audio required")
    if type(max_nfev) is not int or not 1 <= max_nfev <= 100:
        raise ValueError("Invalid optimizer budget")
    if edges is None:
        edges = [240, 1500, 6000]
    if not dynamic_band.edges_ok(edges):
        raise ValueError("Invalid dynamic-band edges")
    edges = list(edges)
    bands = len(edges)+1
    parameters_count = 3*bands
    desired = features.descriptors(features.power(features.spec(reference)))
    scale = 20*np.log10(max(float(np.sqrt(np.mean(source.astype("d")**2))), 1e-5))
    calls = 0

    def recipe(parameters):
        weights = np.zeros((bands, 7))
        for column, start in ((0, 0), (1, bands), (3, 2*bands)):
            values = parameters[start:start+bands]
            weights[:, column] = values - np.mean(values)
        return dict(edges=edges.copy(), scale=float(scale), weights=weights.tolist())

    def residual(parameters):
        nonlocal calls
        calls += 1
        rendered = dynamic_band.replay(source, recipe(parameters), 1.)
        actual = features.descriptors(features.power(features.spec(rendered)))
        tone = (actual["tone"] - desired["tone"]).ravel()
        dynamics = actual["level"] - desired["level"]
        return np.r_[tone/np.sqrt(3), .28*dynamics,
                     .16*parameters, .12*np.diff(parameters[:bands])]

    def jacobian(parameters):
        # Replay quantizes intermediate samples to float32. Relative perturbations
        # at zero disappear in that quantization. Use a fixed 0.1 dB step.
        steps = np.eye(parameters_count)*.1
        return np.column_stack([(residual(parameters+step)-residual(parameters-step))/.2
                                for step in steps])

    result = optimize.least_squares(residual, np.zeros(parameters_count), jac=jacobian,
                                    bounds=(-6., 6.), max_nfev=max_nfev,
                                    ftol=.003, xtol=.003)
    objective = float(np.mean(residual(result.x)**2))
    return dict(recipe=recipe(result.x), training_objective=objective, evaluations=calls)
