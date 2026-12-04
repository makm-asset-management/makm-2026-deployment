"""Illustrative gravity-driven bellows and oxygen-transfer sizing."""

import argparse
import math


GRAVITY_M_S2 = 9.80665
WATER_DENSITY_KG_M3 = 1000.0
AIR_OXYGEN_MOLE_FRACTION = 0.2095
OXYGEN_MOLAR_MASS_G_MOL = 31.998
GAS_CONSTANT_J_MOL_K = 8.314462618


def finite_number(value):
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a number") from exc
    if not math.isfinite(number):
        raise argparse.ArgumentTypeError("must be finite")
    return number


def positive(value):
    number = finite_number(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


def nonnegative(value):
    number = finite_number(value)
    if number < 0:
        raise argparse.ArgumentTypeError("must be zero or greater")
    return number


def efficiency(value):
    number = finite_number(value)
    if not 0 <= number <= 100:
        raise argparse.ArgumentTypeError("must be between 0 and 100 percent")
    return number


def temperature(value):
    number = finite_number(value)
    if number <= -273.15:
        raise argparse.ArgumentTypeError("must be above absolute zero (-273.15 C)")
    return number


def calculate(area_m2, stroke_m, cycles_per_min, diffuser_depth_m,
              pressure_losses_kpa, water_mass_kg, transfer_efficiency_percent,
              ambient_pressure_kpa=101.325, air_temperature_c=20):
    """Return idealized sizing results for inputs in the named units."""
    values = (area_m2, stroke_m, cycles_per_min, diffuser_depth_m,
              pressure_losses_kpa, water_mass_kg, transfer_efficiency_percent,
              ambient_pressure_kpa, air_temperature_c)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("all inputs must be finite")
    if area_m2 <= 0 or stroke_m <= 0 or cycles_per_min <= 0 or ambient_pressure_kpa <= 0:
        raise ValueError("area, stroke, cycle rate, and ambient pressure must be positive")
    if diffuser_depth_m < 0 or pressure_losses_kpa < 0 or water_mass_kg < 0:
        raise ValueError("depth, pressure losses, and water mass must be nonnegative")
    if not 0 <= transfer_efficiency_percent <= 100:
        raise ValueError("transfer efficiency must be between 0 and 100 percent")
    if air_temperature_c <= -273.15:
        raise ValueError("air temperature must be above absolute zero")
    sweep_m3 = area_m2 * stroke_m
    pressure_pa = (
        WATER_DENSITY_KG_M3 * GRAVITY_M_S2 * diffuser_depth_m
        + pressure_losses_kpa * 1000
    )
    force_n = pressure_pa * area_m2
    mass_kg = force_n / GRAVITY_M_S2
    applied_force_n = water_mass_kg * GRAVITY_M_S2
    available_pressure_pa = applied_force_n / area_m2
    ambient_pa = ambient_pressure_kpa * 1000
    discharge_m3 = sweep_m3 * (ambient_pa / (ambient_pa + pressure_pa))
    oxygen_g_cycle = (
        sweep_m3 * ambient_pa / (GAS_CONSTANT_J_MOL_K * (air_temperature_c + 273.15))
        * AIR_OXYGEN_MOLE_FRACTION * OXYGEN_MOLAR_MASS_G_MOL
    )
    oxygen_g_hour = oxygen_g_cycle * cycles_per_min * 60
    results = {
        "swept_air_l_per_cycle": sweep_m3 * 1000,
        "ideal_discharge_air_l_per_cycle": discharge_m3 * 1000,
        "required_gauge_pressure_kpa": pressure_pa / 1000,
        "required_force_n": force_n,
        "minimum_water_mass_kg": mass_kg,
        "applied_force_n": applied_force_n,
        "available_pressure_kpa": available_pressure_pa / 1000,
        "pressure_margin_kpa": (available_pressure_pa - pressure_pa) / 1000,
        "theoretical_oxygen_g_per_hour": oxygen_g_hour,
        "estimated_oxygen_transferred_g_per_hour": (
            oxygen_g_hour * (transfer_efficiency_percent / 100)
        ),
    }
    if not all(math.isfinite(value) for value in results.values()):
        raise ValueError("inputs produce results outside the supported numeric range")
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Illustrative bellows sizing; oxygen transfer is an estimate, not measured DO."
    )
    parser.add_argument("--area-m2", type=positive, required=True,
                        help="effective bellows area in m2")
    parser.add_argument("--stroke-m", type=positive, required=True,
                        help="effective bellows stroke in m")
    parser.add_argument("--cycles-per-min", type=positive, required=True,
                        help="complete intake/discharge cycles per minute")
    parser.add_argument("--diffuser-depth-m", type=nonnegative, required=True,
                        help="diffuser depth below water surface in m")
    parser.add_argument("--pressure-losses-kpa", type=nonnegative, required=True,
                        help="additional gauge pressure losses in kPa")
    parser.add_argument("--water-mass-kg", type=nonnegative, required=True,
                        help="water mass directly applied to the bellows in kg")
    parser.add_argument("--transfer-efficiency-percent", type=efficiency, required=True,
                        help="assumed fraction of supplied oxygen transferred, in percent")
    parser.add_argument("--ambient-pressure-kpa", type=positive, default=101.325,
                        help="absolute intake atmospheric pressure in kPa (default: 101.325)")
    parser.add_argument("--air-temperature-c", type=temperature, default=20.0,
                        help="intake air temperature in C (default: 20)")
    args = parser.parse_args(argv)
    try:
        result = calculate(
            args.area_m2, args.stroke_m, args.cycles_per_min, args.diffuser_depth_m,
            args.pressure_losses_kpa, args.water_mass_kg, args.transfer_efficiency_percent,
            args.ambient_pressure_kpa, args.air_temperature_c,
        )
    except (OverflowError, ZeroDivisionError, ValueError) as exc:
        parser.error(f"cannot calculate with these inputs: {exc}")

    print("Idealized bellows sizing (not a validated design)")
    print(f"Swept intake air: {result['swept_air_l_per_cycle']:.3f} L/cycle")
    print(f"Ideal discharge air at diffuser pressure (if pressure is adequate): {result['ideal_discharge_air_l_per_cycle']:.3f} L/cycle")
    print(f"Required gauge pressure: {result['required_gauge_pressure_kpa']:.3f} kPa")
    print(f"Required bellows force: {result['required_force_n']:.3f} N")
    print(f"Minimum directly applied water mass: {result['minimum_water_mass_kg']:.3f} kg")
    print(f"Applied water force: {result['applied_force_n']:.3f} N")
    print(f"Available gauge pressure: {result['available_pressure_kpa']:.3f} kPa")
    print(f"Pressure margin: {result['pressure_margin_kpa']:.3f} kPa")
    if result["pressure_margin_kpa"] < 0:
        print("WARNING: Available pressure is below required pressure; diffuser delivery is not established.")
    print(f"Theoretical oxygen supplied (if pressure is adequate): {result['theoretical_oxygen_g_per_hour']:.3f} g O2/hour")
    print(f"Estimated oxygen transferred (if pressure is adequate): {result['estimated_oxygen_transferred_g_per_hour']:.3f} g O2/hour")
    print("Estimated transfer is not measured dissolved oxygen concentration.")


if __name__ == "__main__":
    main()
