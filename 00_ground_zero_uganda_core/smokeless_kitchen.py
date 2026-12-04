"""Assumption-driven cooking energy and solar-battery screening arithmetic."""

import argparse
import json
import math


def calculate(
    cooking_heat_kwh_per_day,
    thermal_retention_reduction_fraction,
    induction_efficiency_fraction,
    inverter_efficiency_fraction,
    battery_charge_efficiency_fraction,
    battery_discharge_efficiency_fraction,
    battery_depth_of_discharge_fraction,
    battery_capacity_kwh,
    battery_autonomy_days,
    pv_array_kwp,
    peak_sun_hours_per_day,
    pv_system_efficiency_fraction,
    baseline_wood_use_kg_per_day=None,
    wood_heating_value_kwh_per_kg=None,
    baseline_stove_efficiency_fraction=None,
    wood_mass_per_tree_equivalent_kg=None,
):
    """Return screening estimates from explicit, user-supplied assumptions."""
    required = (
        cooking_heat_kwh_per_day,
        thermal_retention_reduction_fraction,
        induction_efficiency_fraction,
        inverter_efficiency_fraction,
        battery_charge_efficiency_fraction,
        battery_discharge_efficiency_fraction,
        battery_depth_of_discharge_fraction,
        battery_capacity_kwh,
        battery_autonomy_days,
        pv_array_kwp,
        peak_sun_hours_per_day,
        pv_system_efficiency_fraction,
    )
    if not all(math.isfinite(value) for value in required):
        raise ValueError("all required inputs must be finite")
    if cooking_heat_kwh_per_day <= 0 or battery_autonomy_days <= 0:
        raise ValueError("cooking heat and battery autonomy must be positive")
    if battery_capacity_kwh < 0 or pv_array_kwp < 0:
        raise ValueError("battery capacity and PV array rating must be nonnegative")
    if peak_sun_hours_per_day <= 0:
        raise ValueError("peak sun hours must be positive")

    efficiencies = {
        "induction efficiency": induction_efficiency_fraction,
        "inverter efficiency": inverter_efficiency_fraction,
        "battery charge efficiency": battery_charge_efficiency_fraction,
        "battery discharge efficiency": battery_discharge_efficiency_fraction,
        "battery depth of discharge": battery_depth_of_discharge_fraction,
        "PV system efficiency": pv_system_efficiency_fraction,
    }
    if any(not 0 < value <= 1 for value in efficiencies.values()):
        raise ValueError("equipment efficiencies and battery depth of discharge must be in (0, 1]")
    if not 0 <= thermal_retention_reduction_fraction < 1:
        raise ValueError("thermal retention reduction must be in [0, 1)")

    wood_inputs = (
        baseline_wood_use_kg_per_day,
        wood_heating_value_kwh_per_kg,
        baseline_stove_efficiency_fraction,
        wood_mass_per_tree_equivalent_kg,
    )
    if any(value is not None for value in wood_inputs):
        if any(value is None for value in wood_inputs):
            raise ValueError("all wood and tree-equivalent inputs must be supplied together")
        if not all(math.isfinite(value) for value in wood_inputs):
            raise ValueError("all wood and tree-equivalent inputs must be finite")
        if baseline_wood_use_kg_per_day < 0:
            raise ValueError("baseline wood use must be nonnegative")
        if wood_heating_value_kwh_per_kg <= 0 or wood_mass_per_tree_equivalent_kg <= 0:
            raise ValueError("wood heating value and tree-equivalent mass must be positive")
        if not 0 < baseline_stove_efficiency_fraction <= 1:
            raise ValueError("baseline stove efficiency must be in (0, 1]")

    reduced_heat = cooking_heat_kwh_per_day * (1 - thermal_retention_reduction_fraction)
    electric_demand = reduced_heat / induction_efficiency_fraction
    round_trip_efficiency = (
        battery_charge_efficiency_fraction
        * battery_discharge_efficiency_fraction
        * inverter_efficiency_fraction
    )
    usable_battery_energy = (
        battery_capacity_kwh
        * battery_depth_of_discharge_fraction
        * battery_discharge_efficiency_fraction
        * inverter_efficiency_fraction
    )
    pv_generation = pv_array_kwp * peak_sun_hours_per_day * pv_system_efficiency_fraction
    pv_stored_output = pv_generation * round_trip_efficiency
    required_battery_capacity = (
        electric_demand
        * battery_autonomy_days
        / (
            battery_depth_of_discharge_fraction
            * battery_discharge_efficiency_fraction
            * inverter_efficiency_fraction
        )
    )
    required_pv_rating = (
        electric_demand
        / (peak_sun_hours_per_day * pv_system_efficiency_fraction * round_trip_efficiency)
    )

    result = {
        "baseline_cooking_heat_kwh_per_day": cooking_heat_kwh_per_day,
        "estimated_cooking_heat_after_retention_kwh_per_day": reduced_heat,
        "estimated_induction_electricity_demand_kwh_per_day": electric_demand,
        "battery_capacity_input_kwh": battery_capacity_kwh,
        "estimated_battery_deliverable_energy_kwh": usable_battery_energy,
        "estimated_battery_autonomy_days": usable_battery_energy / electric_demand,
        "estimated_battery_nameplate_capacity_for_autonomy_kwh": required_battery_capacity,
        "pv_array_input_kwp": pv_array_kwp,
        "estimated_pv_generation_kwh_per_day": pv_generation,
        "estimated_pv_deliverable_energy_through_storage_kwh_per_day": pv_stored_output,
        "estimated_daily_energy_shortfall_after_storage_kwh": max(
            0, electric_demand - pv_stored_output
        ),
        "estimated_pv_rating_for_daily_demand_kwp": required_pv_rating,
    }

    if baseline_wood_use_kg_per_day is not None:
        heat_reduction = cooking_heat_kwh_per_day * thermal_retention_reduction_fraction
        estimated_wood_avoided = min(
            baseline_wood_use_kg_per_day,
            heat_reduction
            / (wood_heating_value_kwh_per_kg * baseline_stove_efficiency_fraction),
        )
        result.update({
            "baseline_wood_use_input_kg_per_day": baseline_wood_use_kg_per_day,
            "estimated_wood_use_avoided_kg_per_day": estimated_wood_avoided,
            "estimated_tree_equivalent_mass_units_per_day": (
                estimated_wood_avoided / wood_mass_per_tree_equivalent_kg
            ),
        })

    if not all(math.isfinite(value) for value in result.values()):
        raise ValueError("inputs produce results outside the supported numeric range")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Screening estimates only; not equipment sizing, installation guidance, "
            "or a guarantee of savings or safety."
        )
    )
    arguments = (
        ("cooking-heat-kwh-per-day", "measured or assumed useful cooking heat demand, kWh/day"),
        ("thermal-retention-reduction-fraction", "assumed reduction in cooking heat demand, [0, 1)"),
        ("induction-efficiency-fraction", "assumed induction efficiency, (0, 1]"),
        ("inverter-efficiency-fraction", "assumed inverter efficiency, (0, 1]"),
        ("battery-charge-efficiency-fraction", "assumed battery charge efficiency, (0, 1]"),
        ("battery-discharge-efficiency-fraction", "assumed battery discharge efficiency, (0, 1]"),
        ("battery-depth-of-discharge-fraction", "assumed permitted depth of discharge, (0, 1]"),
        ("battery-capacity-kwh", "candidate certified battery nameplate capacity, kWh"),
        ("battery-autonomy-days", "desired screening autonomy period, days"),
        ("pv-array-kwp", "candidate PV array rating, kWp"),
        ("peak-sun-hours-per-day", "site-specific assumed peak sun hours per day"),
        ("pv-system-efficiency-fraction", "assumed PV system efficiency/derating fraction, (0, 1]"),
    )
    for name, help_text in arguments:
        parser.add_argument("--" + name, type=float, required=True, help=help_text)
    parser.add_argument("--baseline-wood-use-kg-per-day", type=float)
    parser.add_argument("--wood-heating-value-kwh-per-kg", type=float)
    parser.add_argument("--baseline-stove-efficiency-fraction", type=float)
    parser.add_argument("--wood-mass-per-tree-equivalent-kg", type=float)

    args = parser.parse_args(argv)
    try:
        result = calculate(**vars(args))
    except (ValueError, OverflowError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    result["warnings"] = [
        "Screening estimates only; inputs are user-supplied and are not independently verified.",
        "Not equipment sizing, installation guidance, or a validated prediction of performance.",
        "Use certified induction appliances and battery equipment with qualified installers; do not build or modify battery packs.",
        "No emissions, risk, health, environmental benefit, fuel savings, or tree savings are guaranteed.",
        "Tree-equivalent output is an arithmetic mass conversion, not a count of trees actually saved.",
        "Validate assumptions with representative local measurements and qualified review before making decisions.",
    ]
    print(json.dumps(result, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
