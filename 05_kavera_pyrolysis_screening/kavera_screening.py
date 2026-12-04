"""Screening arithmetic for characterized mixed feed, not a process design."""

import argparse
import json
import math


WATER_HEAT_CAPACITY_KJ_PER_KG_C = 4.186


def calculate(feed_mass_kg, soil_fraction, moisture_fraction,
              characterized_polymer_fraction,
              measured_condensate_yield_kg_per_kg_polymer,
              heat_removal_kj_per_kg_condensate, cooling_water_delta_c,
              characterized_residue_mass_kg,
              user_selected_tea_rate_l_per_kg_residue):
    """Return a screening estimate using only supplied characterization."""
    values = (feed_mass_kg, soil_fraction, moisture_fraction,
              characterized_polymer_fraction,
              measured_condensate_yield_kg_per_kg_polymer,
              heat_removal_kj_per_kg_condensate, cooling_water_delta_c,
              characterized_residue_mass_kg,
              user_selected_tea_rate_l_per_kg_residue)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("all inputs must be finite")
    if feed_mass_kg <= 0 or cooling_water_delta_c <= 0:
        raise ValueError("feed mass and cooling water temperature rise must be positive")
    fractions = (soil_fraction, moisture_fraction, characterized_polymer_fraction)
    if any(value < 0 or value > 1 for value in fractions):
        raise ValueError("feed fractions must be between 0 and 1")
    if math.fsum(fractions) > 1:
        raise ValueError("disjoint feed fractions must sum to at most 1")
    if not 0 <= measured_condensate_yield_kg_per_kg_polymer <= 1:
        raise ValueError("measured condensate yield must be between 0 and 1 kg/kg polymer")
    if (heat_removal_kj_per_kg_condensate < 0 or characterized_residue_mass_kg < 0
            or user_selected_tea_rate_l_per_kg_residue < 0):
        raise ValueError("heat removal, residue mass, and tea rate must be nonnegative")

    polymer_kg = feed_mass_kg * characterized_polymer_fraction
    condensate_kg = polymer_kg * measured_condensate_yield_kg_per_kg_polymer
    duty_kj = condensate_kg * heat_removal_kj_per_kg_condensate
    result = {
        "input_feed_mass_kg": feed_mass_kg,
        "soil_mass_kg": feed_mass_kg * soil_fraction,
        "moisture_mass_kg": feed_mass_kg * moisture_fraction,
        "characterized_polymer_mass_kg": polymer_kg,
        "unclassified_feed_mass_kg": feed_mass_kg * (1 - math.fsum(fractions)),
        "estimated_condensate_kg": condensate_kg,
        "estimated_cooling_duty_kj": duty_kj,
        "estimated_cooling_water_kg": duty_kj / WATER_HEAT_CAPACITY_KJ_PER_KG_C / cooling_water_delta_c,
        "characterized_residue_mass_kg": characterized_residue_mass_kg,
        "calculated_compost_tea_volume_l": characterized_residue_mass_kg * user_selected_tea_rate_l_per_kg_residue,
    }
    if not all(math.isfinite(value) for value in result.values()):
        raise ValueError("inputs produce results outside the supported numeric range")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Screening only: condensate is not certified fuel; cooling duty is not equipment design."
    )
    arguments = (
        ("feed-mass-kg", "wet feed mass in kg"),
        ("soil-fraction", "disjoint soil fraction of wet feed, 0 to 1"),
        ("moisture-fraction", "disjoint moisture fraction of wet feed, 0 to 1"),
        ("characterized-polymer-fraction", "disjoint characterized polymer fraction of wet feed, 0 to 1"),
        ("measured-condensate-yield-kg-per-kg-polymer", "measured condensate yield in kg per kg polymer, 0 to 1"),
        ("heat-removal-kj-per-kg-condensate", "user-supplied heat removal in kJ per kg condensate"),
        ("cooling-water-delta-c", "cooling-water temperature rise in degrees C"),
        ("characterized-residue-mass-kg", "independently characterized residue mass in kg"),
        ("user-selected-tea-rate-l-per-kg-residue", "user-selected tea rate in L per kg residue, not a recommendation"),
    )
    for name, help_text in arguments:
        parser.add_argument("--" + name, type=float, required=True, help=help_text)
    args = parser.parse_args(argv)
    try:
        result = calculate(**vars(args))
    except (ValueError, OverflowError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    result["warnings"] = [
        "Screening estimates only; not equipment design or operating instructions.",
        "Estimated condensate is not identified or certified as fuel.",
        "Residue is not presumed plastic-free or safe for reuse; biological inoculation does not remove contaminants.",
        "Compost-tea rate is user-selected and is not a recommendation.",
        "Any actual process or residue reuse requires qualified review, representative characterization, emissions controls, fire/pressure safeguards, and applicable permits.",
    ]
    print(json.dumps(result, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
