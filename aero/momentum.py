"""Versioned actuator closure for DMS development, not a complete rotor solver.

Ayati et al. (2019), https://doi.org/10.5194/wes-4-653-2019,
equations 5 and 6. Induction a = 1 - U_disk/U_inlet.
"""
import math


MODEL = 'ayati2019_steiros_hultmark_glauert_eq5_eq6_v1'
CONTINUOUS_MODEL = 'steiros_hultmark_eq4_eq6_uncorrected_v1'
CLASSICAL_BUHL_MODEL = 'classical_buhl_F1_reference_v1'


def actuator_state(induction, model=MODEL):
    if model not in (MODEL, CONTINUOUS_MODEL, CLASSICAL_BUHL_MODEL):
        raise ValueError('Unknown momentum closure')
    if isinstance(induction, bool) or not isinstance(induction, (int, float)) or not math.isfinite(induction) or not 0 <= induction <= 1:
        raise ValueError('Induction must be finite in [0,1]')
    a = float(induction)
    if model == CLASSICAL_BUHL_MODEL:
        ct = 4*a*(1-a) if a <= .4 else 8/9-4*a/9+14*a*a/9
        branch = 'Classical momentum' if a <= .4 else 'Buhl F=1 high loading'
    elif a <= .7 or model == CONTINUOUS_MODEL:
        ct = 4./3.*a*(3.-a)/(1.+a)
        branch = 'Steiros-Hultmark'
    else:
        ct = .889-(.0203-(a-.143)**2)/.6427
        branch = 'Glauert empirical high loading'
    return {'model': model, 'induction': a, 'disk_speed_ratio': 1.-a,
        'uncorrected_high_induction': model == CONTINUOUS_MODEL and a > .7,
        'wake_speed_ratio': 1.-2*a if model == CLASSICAL_BUHL_MODEL else (1.-a)/(1.+a),
        'thrust_coefficient': ct, 'branch': branch}
