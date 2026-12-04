"""Conceptual three-arm torque and hydraulic energy screening."""

import argparse
import json
import math


GRAVITY = 9.80665
WATER_DENSITY = 1000.0


def calculate(arm_length_m, arm_loads_kg, phase_deg, samples,
              cascade_heads_m, stream_flow_l_s, tap_fraction,
              efficiency, delivery_head_m, target_flow_l_s,
              drive_piston_diameter_mm, delivery_plunger_diameter_mm):
    """Return independent idealized torque and hydraulic screening estimates."""
    numbers = (
        arm_length_m, phase_deg, stream_flow_l_s, tap_fraction, efficiency,
        delivery_head_m, target_flow_l_s, drive_piston_diameter_mm,
        delivery_plunger_diameter_mm, *arm_loads_kg, *cascade_heads_m,
    )
    if not all(math.isfinite(value) for value in numbers):
        raise ValueError("all numeric inputs must be finite")
    if len(arm_loads_kg) != 3 or any(load < 0 for load in arm_loads_kg):
        raise ValueError("exactly three nonnegative arm loads are required")
    if not cascade_heads_m or any(head < 0 for head in cascade_heads_m):
        raise ValueError("cascade heads must be nonnegative and not empty")
    if sum(cascade_heads_m) <= 0:
        raise ValueError("total cascade head must be positive")
    if arm_length_m <= 0 or drive_piston_diameter_mm <= 0 or delivery_plunger_diameter_mm <= 0:
        raise ValueError("arm length and piston diameters must be positive")
    if not isinstance(samples, int) or isinstance(samples, bool) or not 1 <= samples <= 3600:
        raise ValueError("samples must be an integer from 1 to 3600")
    if stream_flow_l_s < 0 or target_flow_l_s < 0 or delivery_head_m <= 0:
        raise ValueError("flows must be nonnegative and delivery head positive")
    if not 0 <= tap_fraction <= 1 or not 0 <= efficiency <= 1:
        raise ValueError("tap fraction and efficiency must be in [0, 1]")

    # Arm positions are in a vertical plane; all specified loads act downward.
    torque_sweep = []
    phase_deg %= 360
    for index in range(samples):
        angle = (phase_deg + 360 * index / samples) % 360
        torques = [
            -load * GRAVITY * arm_length_m * math.cos(math.radians(angle + 120 * arm))
            for arm, load in enumerate(arm_loads_kg)
        ]
        torque_sweep.append({
            "arm_0_angle_deg": angle,
            "arm_torques_nm": torques,
            "net_torque_nm": sum(torques),
        })

    drive_head = sum(cascade_heads_m)
    tapped_flow_m3_s = stream_flow_l_s * tap_fraction / 1000
    drive_pressure_pa = WATER_DENSITY * GRAVITY * drive_head
    delivery_pressure_pa = WATER_DENSITY * GRAVITY * delivery_head_m
    diameter_ratio = drive_piston_diameter_mm / delivery_plunger_diameter_mm
    area_ratio = diameter_ratio * diameter_ratio
    if not all(math.isfinite(value) for value in (drive_head, drive_pressure_pa,
                                                   delivery_pressure_pa, area_ratio)):
        raise ValueError("inputs produce results outside the supported numeric range")
    if delivery_pressure_pa == 0 or area_ratio == 0:
        raise ValueError("inputs produce results outside the supported numeric range")
    available_power_w = drive_pressure_pa * tapped_flow_m3_s
    power_after_efficiency_w = available_power_w * efficiency
    max_delivery_l_s = power_after_efficiency_w / delivery_pressure_pa * 1000
    target_power_w = delivery_pressure_pa * target_flow_l_s / 1000
    # A hypothetical equal-pressure force comparison, not a bucket model.
    result = {
        "description": "Conceptual estimates only; not measured or validated performance.",
        "torque_sweep": torque_sweep,
        "hydraulics": {
            "total_cascade_head_m": drive_head,
            "tapped_flow_l_s": tapped_flow_m3_s * 1000,
            "drive_static_pressure_pa": drive_pressure_pa,
            "delivery_static_pressure_pa": delivery_pressure_pa,
            "ideal_available_gravitational_power_w": available_power_w,
            "power_after_assumed_efficiency_w": power_after_efficiency_w,
            "energy_limited_delivery_flow_l_s": max_delivery_l_s,
            "target_delivery_power_w": target_power_w,
            "target_within_energy_limit": target_power_w <= power_after_efficiency_w,
        },
        "ideal_piston_comparison": {
            "drive_to_delivery_area_ratio": area_ratio,
            "drive_to_delivery_force_ratio_at_equal_pressure": area_ratio,
            "delivery_to_drive_displacement_and_flow_ratio_at_equal_stroke": 1 / area_ratio,
        },
    }
    values = [drive_head, tapped_flow_m3_s, drive_pressure_pa, delivery_pressure_pa,
              available_power_w, power_after_efficiency_w, max_delivery_l_s,
              target_power_w, area_ratio, 1 / area_ratio]
    values.extend(value for sample in torque_sweep
                  for value in (*sample["arm_torques_nm"], sample["net_torque_nm"]))
    if not all(math.isfinite(value) for value in values):
        raise ValueError("inputs produce results outside the supported numeric range")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm-length-m", type=float, required=True)
    parser.add_argument("--arm-loads-kg", type=float, nargs=3, required=True,
                        metavar=("ARM0", "ARM1", "ARM2"))
    parser.add_argument("--phase-deg", type=float, required=True)
    parser.add_argument("--samples", type=int, required=True)
    parser.add_argument("--cascade-heads-m", type=float, nargs="+", required=True)
    parser.add_argument("--stream-flow-l-s", type=float, required=True)
    parser.add_argument("--tap-fraction", type=float, required=True)
    parser.add_argument("--efficiency", type=float, required=True)
    parser.add_argument("--delivery-head-m", type=float, required=True)
    parser.add_argument("--target-flow-l-s", type=float, required=True)
    parser.add_argument("--drive-piston-diameter-mm", type=float, required=True)
    parser.add_argument("--delivery-plunger-diameter-mm", type=float, required=True)
    args = parser.parse_args(argv)
    try:
        result = calculate(**vars(args))
    except (ValueError, OverflowError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
