"""Illustrative sizing arithmetic from the supplied, unvalidated specification."""

import math


def size_station_recovery(
    daily_cherry_tonnes: float = 2.0,
    water_use_m3_per_tonne: float = 4.0,
) -> dict:
    daily_water_m3 = daily_cherry_tonnes * water_use_m3_per_tonne
    moringa_seed_g_per_day = daily_water_m3 * 100.0
    peak_flow_m3_hr = daily_water_m3 / 8.0
    biochar_filter_vol_m3 = round(peak_flow_m3_hr * 0.5, 2)
    dry_husk_kg = daily_cherry_tonnes * 1000.0 * 0.40 * 0.25
    biochar_produced_kg = dry_husk_kg * 0.30
    co2_sequestered_kg = biochar_produced_kg * 2.5
    unit_capacity_m3_day = (4.89 / 1000.0) * (3600.0 / 20.0) * 16.0
    bamboo_lifter_units = math.ceil(daily_water_m3 / unit_capacity_m3_day)

    return {
        "daily_cherry_tonnes": daily_cherry_tonnes,
        "daily_wastewater_m3": round(daily_water_m3, 2),
        "moringa_seed_kg_day": round(moringa_seed_g_per_day / 1000.0, 3),
        "biochar_filter_bed_m3": max(0.5, biochar_filter_vol_m3),
        "daily_biochar_yield_kg": round(biochar_produced_kg, 1),
        "daily_co2_locked_kg": round(co2_sequestered_kg, 1),
        "bamboo_seesaw_units_needed": bamboo_lifter_units,
    }


if __name__ == "__main__":
    print("=== MAKM Immediate Agro-Processing & Water Recovery Sizing ===")
    for tonnes in [1.0, 2.5, 5.0]:
        result = size_station_recovery(daily_cherry_tonnes=tonnes)
        print(
            f"Station ({result['daily_cherry_tonnes']:.1f} t/day cherry) -> "
            f"Water: {result['daily_wastewater_m3']:5.1f} m3/day | "
            f"Moringa: {result['moringa_seed_kg_day']:.2f} kg/day | "
            f"Filter Bed: {result['biochar_filter_bed_m3']:.2f} m3 | "
            f"Biochar Out: {result['daily_biochar_yield_kg']:5.1f} kg/day | "
            f"Bamboo Lifters: {result['bamboo_seesaw_units_needed']} units"
        )
