# Smokeless Kitchen screening calculator

The [mountain-water oscillator](MOUNTAIN_OSCILLATOR.md) is a separate
conceptual torque and hydraulic screening tool with an illustrative geometry model.

This command-line calculator makes assumption-driven estimates for cooking
heat demand, induction electricity, battery autonomy, and PV energy. It is
for screening only: it is not an equipment design, installation guide, or
validated prediction of performance, savings, safety, health, or environmental
benefit. No empirical defaults are built in; supply measured or explicitly
assumed values for every required input.

## Run

From the repository root:

```text
python 06_smokeless_kitchen_screening/smokeless_kitchen.py --cooking-heat-kwh-per-day 5 --thermal-retention-reduction-fraction 0.2 --induction-efficiency-fraction 0.8 --inverter-efficiency-fraction 0.9 --battery-charge-efficiency-fraction 0.9 --battery-discharge-efficiency-fraction 0.9 --battery-depth-of-discharge-fraction 0.8 --battery-capacity-kwh 8 --battery-autonomy-days 1 --pv-array-kwp 2 --peak-sun-hours-per-day 4 --pv-system-efficiency-fraction 0.75
```

The numbers above are hypothetical arithmetic inputs, not defaults,
measurements, or recommendations. All inputs are required. Use `--help` for
the full argument list. Output is JSON, with energy in kWh, PV rating in kWp,
and autonomy in days.

## Assumptions and limits

`--cooking-heat-kwh-per-day` is useful heat demand before the retention
improvement. The supplied thermal-retention reduction is applied to that
demand, then induction efficiency converts the remaining heat demand to
estimated electricity use. These are separate assumptions; provide values
from representative measurements or a documented local assessment rather
than treating the example as a performance claim.

Battery autonomy is calculated from nameplate capacity, depth of discharge,
battery discharge efficiency, and inverter efficiency. Required nameplate
capacity is an arithmetic estimate for the specified autonomy period; it does
not select or size a product. PV generation is array rating times peak sun
hours times the user-supplied PV system efficiency. The PV energy comparison
conservatively assumes all generated PV energy passes through the battery
charge/discharge and inverter path; it does not model direct PV use, weather
variability, seasonal conditions, wiring, controls, or other household loads.
The output is not a guarantee of energy availability.

Wood displacement is optional. To request it, provide all four inputs:
baseline wood use in kg/day, wood heating value in kWh/kg, baseline stove
efficiency, and wood mass per tree-equivalent in kg. The result is a
fuel-mass estimate bounded by reported baseline wood use; the tree-equivalent
is a user-defined mass conversion, not an estimate of actual trees saved.
These outputs do not establish emissions reductions or ecological outcomes.

Use certified induction appliances and battery equipment with qualified
installers. Do not build or modify battery packs. Check equipment requirements
and local electrical and fire-safety rules with qualified professionals.

Run focused tests from the repository root:

```text
python -m unittest discover -s 06_smokeless_kitchen_screening -p "test_*.py"
```
