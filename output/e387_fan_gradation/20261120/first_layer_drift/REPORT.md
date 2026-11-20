# E387 wall shear and adjacent flow

Original mesh, solver updates 201 to 301. Each station uses the same wall node and first fluid neighbor at every update.

| Surface | x/c | First-cell tangential speed / freestream, 201 to 301 | Tangential skin friction, 201 to 301 | Wall viscosity change |
|---|---:|---:|---:|---:|
| upper | 0.100 | 0.05562 to 0.04310 | 0.05542 to 0.04294 | -0.007% |
| lower | 0.100 | 0.05624 to 0.04342 | 0.05626 to 0.04344 | +0.003% |
| upper | 0.250 | 0.05642 to 0.04365 | 0.05641 to 0.04364 | -0.003% |
| lower | 0.250 | 0.05625 to 0.04344 | 0.05628 to 0.04346 | +0.002% |
| upper | 0.500 | 0.05586 to 0.04310 | 0.05580 to 0.04306 | +0.001% |
| lower | 0.500 | 0.05625 to 0.04344 | 0.05628 to 0.04347 | +0.001% |
| upper | 0.750 | 0.05529 to 0.04263 | 0.05516 to 0.04252 | +0.003% |
| lower | 0.750 | 0.05622 to 0.04341 | 0.05625 to 0.04344 | +0.001% |
| upper | 0.900 | 0.05527 to 0.04261 | 0.05514 to 0.04251 | +0.003% |
| lower | 0.900 | 0.05625 to 0.04348 | 0.05627 to 0.04350 | +0.001% |

| Chord interval | Signed shear drag change | Fraction of absolute nodal change |
|---|---:|---:|
| <0.1 | -0.00237447 | 9.38% |
| 0.1 to <0.7 | -0.01533403 | 60.54% |
| 0.7 to <0.95 | -0.00634031 | 25.03% |
| >=0.95 | -0.00127827 | 5.05% |

The speed is sampled at one adjoining fluid node per station. It measures local velocity evolution; a full boundary-layer thickness and the separate effects of transport and turbulence closure require other evidence.
