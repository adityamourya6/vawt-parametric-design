# Result: Cheng rotor, tip speed ratio 1.46, first mesh (784,610 cells), 2° steps (amendment A)

| Revolution | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Cp | 0.022 | −0.089 | −0.116 | −0.110 | −0.106 | −0.109 |

- **Measured (Cheng et al. 2017):** +0.105.
- **Simulated:** −0.108, the mean of revolutions 4–6. Difference −0.213.
- **Gate:** the 0.04 limit is **failed on this mesh**.
- **Settle rule:** not formally completed. The check after revolution 6 gave −0.047, because revolution 1 was still in the window. Revolutions 3–6 stay within −0.106 to −0.116.
- **Interruption:** Windows restarted the PC at 05:44 (system log), 4 minutes into revolution 7. With the user's agreement, revolution 7 was not rerun.
- **Diagnostics:** blade y+ median 10.9, in the buffer layer; most steps used about 9 of 15 inner iterations. See `../PREREGISTRATION_B.md`.
- **Scope:** one CFD set-up compared with one measured point. This says nothing yet about QBlade, about our designs, or about TSR 1.80.
