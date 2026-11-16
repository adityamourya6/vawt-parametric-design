# Numbered checkpoint output verified on a matched short replay

Two continuous three-update serial runs start from the identical1008-update checkpoint, retaining cap80, CFL2, LOW_MACH_PREC=YES,1e-6 target, physical inputs, executable and mesh. The control uses the prior output policy. The candidate changes only OUTPUT_WRT_FREQ=1 and WRT_RESTART_OVERWRITE/WRT_SURFACE_OVERWRITE=NO.

Numeric histories, native endpoint fields and parsed wall endpoints match exactly; complete native and wall endpoint file hashes also match. All recorded inner targets pass. Numbered files at local indices1 and2 correspond to2 and3 completed updates (lineage1010/1011). The final numbered copies match the base filenames. Source files remain unchanged. This verifies the short I/O procedure, not a physical result or a guarantee about every future state.

Pinned v8.6.0 source excerpts and hashes are retained in source_audit.json. CConfig appends six-digit inner counters for a single-zone steady run. COutput writes the base file and, when requested, a numbered copy; steady periodic output requires a positive counter divisible by frequency. Source links: https://github.com/su2code/SU2/blob/v8.6.0/Common/src/CConfig.cpp and https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/src/output/COutput.cpp .

Two focused tests pass for source/input/executable/mesh identities, output-only option isolation, exact histories and endpoint files, finite numbered states and counter mapping. Native snapshots, wall files, histories and logs are retained. No aerodynamic/polar flag is promoted.

Next use one continuous301-update run from the preserved1008-update source, with output frequency100 and numbered copies. Expected local indices100/200/300 represent101/201/301 completed branch updates, lineage1109/1209/1309. The final two wall snapshots span exactly the final100 updates. Keep the original three100-window history screen; wall changes are additional observations with no invented release threshold. This avoids assuming equivalence of split restarts. Monitor all inner targets and retain the existing bounded stop policy.
