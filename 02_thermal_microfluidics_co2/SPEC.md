# Module 02 — Thermal Microfluidics & CO2 Mineralization

**Status:** Concept-level, user-supplied specification for technical evaluation only. The pressure-loss coefficients, process assumptions, and claimed performance are illustrative and unvalidated.

## Manifold concept

The supplied concept uses 120-degree Murray's Law Y branches in place of sharp 90-degree turns, for direct-to-chip cooling. It asserts an approximately 77% reduction in minor losses across manifolds. `murray_manifold_sim.py` reproduces the supplied simplified comparison using assumed per-stage coefficients of 1.10 for 90-degree turns and 0.25 for 120-degree turns over 12 stages.

This calculation is not a validated hydraulic model or measured result. It omits system-specific geometry, Reynolds-number effects, surface roughness, fittings, heat transfer, pump behavior, and other design factors. Do not use the reported percentage as a guaranteed efficiency or pressure-drop value.

## Calcium-carbonate mass balance

The supplied reaction is:

`Ca(OH)2 + CO2 -> CaCO3 + H2O`

Molar masses supplied for the calculation are 74.09 g/mol for Ca(OH)2, 44.01 g/mol for CO2, 100.09 g/mol for CaCO3, and 18.02 g/mol for H2O. The resulting theoretical stoichiometry is approximately 0.594 kg CO2 per 1 kg Ca(OH)2. Actual capture, conversion, purity, and energy/material requirements are not established by this calculator.

## Running the calculator

Run `python murray_manifold_sim.py` with Python 3.9 or later. Output is illustrative arithmetic only; engineering design and performance claims require independent analysis and testing.
