# Module 01 — Agritech Water Recovery, Biochar & Bamboo

**Status:** Concept-level, user-supplied specification for technical evaluation only. All dimensions, coefficients, material choices, operating times, and performance claims below are illustrative and unvalidated. They are not a certified or safe-to-build design.

## Illustrative materials and dimensions

- Mature *Oxytenanthera abyssinica* or *Oldeania alpina* bamboo.
- 144 mm outside-diameter beams and a 1440 mm rocker.
- 36 mm telescoping compression cups and 16 mm discharge orifices.
- Moringa seed cake at a nominal 100 g/m3 of water.
- Coffee-husk/bamboo biochar specified as greater than 300 m2/g, placed over gravel and sand.

These are source specifications, not verified procurement or performance requirements. Suitability, strength, water contact, and material quality require qualified review and testing.

## Supplied operating concept

1. Direct wet-mill effluent tangentially into a nominal 1.44 m diameter settling tank.
2. Add Moringa seed cake as a flocculation aid; the supplied material states a 30–45 minute settling/flocculation interval. This is not a validated treatment target.
3. Use gravity head to drive a nominal 1440 mm seesaw (called “Prototype 6” in the supplied text). The source claims it can elevate water up to 5.76 m; this performance has not been demonstrated or independently checked here.
4. Dry sludge and husks beneath passive solar canopies and pyrolyze the biomass to produce biochar.

## Sizing calculator

Run `python sizing_calculator.py` for the supplied illustrative arithmetic. It uses a default water-use factor of 4 m3 per tonne of cherry, a nominal Moringa dose, simplified filter-bed sizing, husk-to-biochar yields, a CO2 factor, and an estimated lifter-unit capacity. The outputs are not process design values.

The [gravity-driven bellows aerator and water cascade](BELLOWS_AERATOR.md) is a separate, unvalidated concept with a calculator for idealized pressure, water-mass threshold, and estimated oxygen transfer.

## Water safety

This concept does **not** establish that treated water is potable, safe for reuse, or compliant with any applicable standard. Do not use water from this concept for drinking or exposure-sensitive purposes without a validated treatment train, independent laboratory testing for the intended use, and qualified regulatory/engineering review. Moringa flocculation and a biochar/gravel/sand bed alone must not be assumed to provide disinfection or remove all chemical and biological hazards.
