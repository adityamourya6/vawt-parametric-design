"""Versioned actuator closure for DMS development, not a complete rotor solver.

Ayati et al. (2019), https://doi.org/10.5194/wes-4-653-2019,
equations 5 and 6. Induction a = 1 - U_disk/U_inlet.
"""
import math


MODEL = 'ayati2019_steiros_hultmark_glauert_eq5_eq6_v1'


def actuator_state(induction):
    if isinstance(induction, bool) or not isinstance(induction, (int, float)) or not math.isfinite(induction) or not 0 <= induction <= 1:
        raise ValueError('Induction must be finite in [0,1]')
    a = float(induction)
    if a <= .7:
        ct = 4./3.*a*(3.-a)/(1.+a)
        branch = 'Steiros-Hultmark'
    else:
        ct = .889-(.0203-(a-.143)**2)/.6427
        branch = 'Glauert empirical high loading'
    return {'model': MODEL, 'induction': a, 'disk_speed_ratio': 1.-a,
        'wake_speed_ratio': (1.-a)/(1.+a), 'thrust_coefficient': ct, 'branch': branch}
