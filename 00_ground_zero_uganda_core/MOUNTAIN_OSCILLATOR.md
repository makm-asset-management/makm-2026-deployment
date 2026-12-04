# Mountain-water oscillator: conceptual screening

This calculator and OpenSCAD model are illustrative, unvalidated concepts:
they do not establish continuous torque, actual pump output, environmental
impact, safety, or a suitable installation. They are not construction,
structural, or pressure-rated designs. All operating values must be supplied
explicitly and independently assessed; none are validated defaults.

## Run

From the repository root, for example:

```text
python 00_ground_zero_uganda_core/mountain_oscillator.py --arm-length-m 1 --arm-loads-kg 10 10 10 --phase-deg 0 --samples 12 --cascade-heads-m 1 2 --stream-flow-l-s 10 --tap-fraction 0.2 --efficiency 0.5 --delivery-head-m 6 --target-flow-l-s 0.5 --drive-piston-diameter-mm 300 --delivery-plunger-diameter-mm 75
```

These are hypothetical arithmetic inputs, not recommended site conditions,
diversion, dimensions, or efficiencies. JSON output uses SI units except
flow in litres/second; pressure is in pascals. `--help` lists inputs. The
300 mm and 75 mm diameters in this *piston comparison* are independent
assumptions, not a claim that a 300 mm bucket is a hydraulic piston. A
100 mm delivery plunger can also be explored by changing the input.

## What is calculated

The torque sweep samples a complete revolution, starting at `phase-deg` and
excluding the duplicate endpoint. Three point loads are fixed at the ends of
equal arms in a vertical plane, at 0, 120 and 240 degrees relative to arm 0.
Each load acts vertically downward, so its signed torque is
`-mass * g * arm_length * cos(angle)` (positive is counterclockwise).
Loads remain constant through the sweep; bucket filling, emptying, inertia,
friction, other forces, linkage motion and pump resistance are not modeled.
In particular, three equal loads cancel at every angle: 120-degree spacing
alone does not ensure continuous torque or eliminate dead centers.

The cascade head is the sum of the explicitly provided stage drops, assuming
the same tapped flow passes each stage with no bypass or extra losses. Static
pressure equivalents use `rho * g * head`. Available gravitational power is
`rho * g * tapped_flow * total_head`; the supplied efficiency, between zero
and one, scales this to an upper energy budget. The maximum energy-limited
average delivery flow is this budget divided by `rho * g * delivery_head`.
The target comparison only checks this energy bound; meeting it does **not**
establish that a mechanism can achieve the target. Flow, friction, leakage,
time variability, net head, dynamic effects and engineering constraints are
not otherwise modeled. Water density is assumed 1000 kg/m³ and gravity
9.80665 m/s².

The separate hypothetical piston comparison uses the squared diameter ratio.
At equal pressure, force scales with piston area; for equal stroke and cycle
frequency, displaced volume and ideal flow scale with area as well. A larger
drive piston therefore has a force advantage but requires proportionally
more drive displacement/flow for the same stroke. This is not a prediction
of pressure multiplication, nor does it connect the torque sweep to the
energy budget or characterize an actual bucket and linkage.

## Geometry

Open `mountain_oscillator.scad` in OpenSCAD. The parameters at the top use
millimetres and degrees, including illustrative 300 mm bucket and 75 mm
plunger diameters, arm length, phase, stroke and clearance. Change the
plunger diameter to 100 mm to visualize the other illustrative example.
The arm spacing is fixed at 120 degrees. This is a schematic assembly: its
linkages and plungers do not simulate kinematics, sealing, loads or fluid
flow; the buckets rotate with the arm rather than representing real bucket
orientation. Assertions reject basic invalid dimensions, not every possible
collision or mechanical incompatibility.

## Focused tests

```text
python -m unittest discover -s 00_ground_zero_uganda_core -p "test_mountain_oscillator.py"
```
