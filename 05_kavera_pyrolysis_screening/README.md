# Kavera pyrolysis screening calculator

**Screening only:** This calculator uses user-supplied characterization and
measured yields. It does not establish technical feasibility, environmental
benefit, or a safe process. Condensate from mixed plastic and soil is **not
certified fuel**, petrol, or diesel. Cooling duty and water mass are not
condenser equipment sizing or a design.

## Run

From the repository root, an illustrative calculation is:

```text
python 05_kavera_pyrolysis_screening/kavera_screening.py --feed-mass-kg 1000 --soil-fraction 0.6 --moisture-fraction 0.1 --characterized-polymer-fraction 0.2 --measured-condensate-yield-kg-per-kg-polymer 0.4 --heat-removal-kj-per-kg-condensate 500 --cooling-water-delta-c 10 --characterized-residue-mass-kg 500 --user-selected-tea-rate-l-per-kg-residue 0.1
```

These numbers are hypothetical arithmetic inputs, not measured values or
recommendations. All inputs are required. Use `--help` for the argument list.
Output is a JSON object; masses are in kg, duty in kJ, and tea volume in L.

Soil, moisture, and characterized polymer are **disjoint fractions of wet
feed**, each from 0 to 1, summing to at most 1; the balance is unclassified.
To estimate condensate per tonne of wet feed, enter 1000 kg of feed. The
measured condensate yield is in kg condensate per kg characterized polymer,
from 0 to 1, and must be representative of the feed. Condensate mass is
polymer mass times this yield. Cooling duty is condensate mass times
user-supplied heat removal per kg of condensate; cooling-water mass divides
that duty by 4.186 kJ/(kg C), the assumed water heat capacity, and the positive
water temperature rise. This ignores heat losses and other cooling loads and
does not determine heat-transfer area, flow rate, or equipment capacity.

Tea volume is the independently characterized residue mass times the
user-selected rate. The rate is **not a recommendation**, and the residue
mass is an input, not a predicted mass balance. All rates and masses must be
nonnegative; feed mass and cooling-water temperature rise must be positive.

## Safety and limitations

Residue is not presumed plastic-free, clean soil, or a safe field amendment.
Biological inoculation does not remove contaminants. Actual handling or reuse
requires feed and residue characterization, emissions controls, fire and
pressure safeguards, qualified engineering, and applicable permits. Neither
the calculation nor a selected tea rate establishes safe reuse.

Run the focused tests with:

```text
python -m unittest discover -s 05_kavera_pyrolysis_screening -p "test_*.py"
```
