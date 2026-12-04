# Gravity-driven bellows aerator and water cascade

**Status:** Concept and illustrative calculator only; not a validated or
safe-to-build design. A water-weighted mechanism could compress a bellows and
push air through a submerged diffuser. A staged black-to-blue-to-white water
cascade is a conceptual arrangement for moving water through treatment stages;
the names do not establish water quality or prescribe verified treatment.

## Run the calculator

From `01_agritech_water_biochar`, for example:

```text
python bellows_aerator.py --area-m2 0.1 --stroke-m 0.2 --cycles-per-min 6 --diffuser-depth-m 1 --pressure-losses-kpa 2 --water-mass-kg 130 --transfer-efficiency-percent 10
```

Inputs are effective bellows area (m2), effective stroke (m), complete cycles
per minute, diffuser depth below the water surface (m), additional pressure
losses (kPa), water mass directly applied to the bellows (kg), and an assumed
oxygen transfer efficiency (0–100 percent). Optionally set absolute intake
atmospheric pressure with `--ambient-pressure-kpa` (default 101.325 kPa) and
intake temperature with `--air-temperature-c` (default 20 C). Depth, losses and
water mass must be nonnegative; area, stroke, cycle rate and
absolute pressure must be positive, and temperature must exceed absolute zero.
Run `python bellows_aerator.py --help` for the argument list.

## Model and limitations

- Swept intake volume is area times stroke. The model assumes a full intake
  stroke at ambient pressure, ideal valves, no leakage or dead volume, and
  isothermal ideal-gas compression. Discharge volume is the intake volume
  multiplied by ambient absolute pressure divided by ambient absolute pressure
  plus the required gauge pressure.
- Required gauge pressure is water density (assumed 1000 kg/m3) times gravity
  (9.80665 m/s2) times diffuser depth, plus the explicitly supplied losses.
  Force is this pressure times bellows area; the minimum water mass is force
  divided by gravity. This assumes the entire water weight acts directly on the
  bellows, with no leverage, friction, bellows resistance, or dynamic effects.
  It is a threshold, not a practical operating margin. Applied force is water
  mass times gravity; available gauge pressure is applied force divided by
  area, and the pressure margin is available minus required pressure. A warning
  is displayed when available pressure is below the required pressure.
- Theoretical oxygen supply uses the swept intake volume, ambient absolute
  pressure and temperature, the ideal-gas law, 20.95% oxygen by volume, and
  31.998 g/mol oxygen. The estimated transferred mass per hour multiplies
  theoretical supply by the **user-provided** efficiency. It is not a measured
  dissolved oxygen concentration and does not account for oxygen demand,
  saturation, mixing, or changes in water flow and composition. Discharge
  volume and oxygen values assume sufficient pressure to reach the diffuser;
  they do not predict delivery when the applied pressure is inadequate.

Actual pressure, leakage, valve behavior, diffuser performance, oxygen transfer,
and treatment efficacy require measurement and validation. Aeration does not
guarantee elimination of anaerobic pockets, self-regulation, oxygen delivery,
or safe water. Drinking or other exposure-sensitive uses require a validated
treatment train, independent testing, and qualified regulatory and engineering
review.
