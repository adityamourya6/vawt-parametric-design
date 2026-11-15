# High-CFL flow linear headroom follow-up

This 21-update run repeats the first 21 updates of the previous fixed-CFL-100 pilot from the identical original checkpoint. Only LINEAR_SOLVER_ITER changes from 20 to 40; ITER changes to bound the matched prefix. All other saved options and the input mesh/restart match.

The flow solver takes 26 iterations and reaches its configured 1e-6 inner tolerance at all 21 updates (zero misses). Raising the cap removes the inner flow truncation, but changes the outer transition log residual by at most 2.60e-8 over the prefix. Maximum absolute CL, CD and CMz differences are approximately 1.93e-8, 1.02e-9 and 6.48e-9. These changes are too small in this finite comparison to support blaming the observed outer behavior on the flow cap. This does not establish insensitivity over a longer window or at other conditions.

The flow linear target is now demonstrated at high CFL; steady nonlinear convergence and aerodynamic validity remain unestablished. Both transition state fields are retained, raw evidence is preserved, source checkpoint bytes are unchanged, and the focused SU2 suite has 27 passing tests.

The next investigation should use a longer fixed-CFL history with verified adequate linear headroom and the unchanged three-window convergence screen. Fixed CFL 25.393 is the conservative continuation candidate because the paired pilot resolved its flow linear systems and had the better endpoint density/transition residuals. That is a numerical experiment choice, not evidence of an optimal CFL or physical accuracy.
