# Default envelope and CAD workspace cleanup

On 4 November 2026 the user requested using the default blade's envelope.
R_max is therefore fixed at **137.9674914715258 mm**, the conservative upper
radius already recorded for the reproduced baseline in run14. It includes the
existing 1e-7 mm numerical guard. The underlying sampled maximum is
137.95362715279396 mm; the chosen limit provides the baseline's conservative
computational enclosure, not an assertion of its exact physical radius.

The definition is stored in `designs/helical_envelope_default.json` and is
consistent with the native default design and approved-bound metadata. New
native builds cannot change or omit this fixed limit. Historical trial inputs
and their `pending_limit` records are preserved; a separate assessment applies
the new limit to those already evaluated geometries.

`envelope_assessment.json` records four radial passes: baseline, radius-minus,
twist-plus and scale-minus. Radius-plus, twist-minus and scale-plus are outside
the fixed envelope. A valid native solid can still fail this radial gate.

`cad_cleanup.json` records 16 initially open documents and 15 closures. The
parameter baseline remains open and active. Clean saved trial files and the
clean reference were closed without saving. Six unsaved generated diagnostic
parts were discarded at the user's request. Unknown documents and modified
saved work are protected by the cleanup helper. No saved CAD artifact was
deleted, and the tracked reference file remains unchanged.

The prior native body checks and radial bounds are reused; geometry was not
changed merely to classify these trials. This step does not validate rotor
spacing, support contacts, CFD or physical performance. Eight automated tests
cover the design/dependency and radial gates, including enforcement of the
fixed limit for new designs while historical records remain readable.
