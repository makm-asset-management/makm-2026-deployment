import json
import subprocess
import sys
import unittest
from pathlib import Path

from smokeless_kitchen import calculate


SCRIPT = Path(__file__).with_name("smokeless_kitchen.py")
BASE_INPUTS = {
    "cooking_heat_kwh_per_day": 5,
    "thermal_retention_reduction_fraction": 0.2,
    "induction_efficiency_fraction": 0.8,
    "inverter_efficiency_fraction": 0.9,
    "battery_charge_efficiency_fraction": 0.9,
    "battery_discharge_efficiency_fraction": 0.9,
    "battery_depth_of_discharge_fraction": 0.8,
    "battery_capacity_kwh": 8,
    "battery_autonomy_days": 1,
    "pv_array_kwp": 2,
    "peak_sun_hours_per_day": 4,
    "pv_system_efficiency_fraction": 0.75,
}
CLI_ARGS = [
    "--cooking-heat-kwh-per-day", "5",
    "--thermal-retention-reduction-fraction", "0.2",
    "--induction-efficiency-fraction", "0.8",
    "--inverter-efficiency-fraction", "0.9",
    "--battery-charge-efficiency-fraction", "0.9",
    "--battery-discharge-efficiency-fraction", "0.9",
    "--battery-depth-of-discharge-fraction", "0.8",
    "--battery-capacity-kwh", "8",
    "--battery-autonomy-days", "1",
    "--pv-array-kwp", "2",
    "--peak-sun-hours-per-day", "4",
    "--pv-system-efficiency-fraction", "0.75",
]


class SmokelessKitchenTests(unittest.TestCase):
    def test_energy_battery_and_pv_estimates(self):
        result = calculate(**BASE_INPUTS)
        self.assertAlmostEqual(result["estimated_cooking_heat_after_retention_kwh_per_day"], 4)
        self.assertAlmostEqual(result["estimated_induction_electricity_demand_kwh_per_day"], 5)
        self.assertAlmostEqual(result["estimated_battery_deliverable_energy_kwh"], 5.184)
        self.assertAlmostEqual(result["estimated_battery_autonomy_days"], 5.184 / 5)
        self.assertAlmostEqual(
            result["estimated_battery_nameplate_capacity_for_autonomy_kwh"],
            5 / (0.8 * 0.9 * 0.9),
        )
        self.assertAlmostEqual(result["estimated_pv_generation_kwh_per_day"], 6)
        self.assertAlmostEqual(
            result["estimated_pv_deliverable_energy_through_storage_kwh_per_day"],
            6 * 0.9 * 0.9 * 0.9,
        )
        self.assertAlmostEqual(
            result["estimated_daily_energy_shortfall_after_storage_kwh"],
            5 - 6 * 0.9 * 0.9 * 0.9,
        )

    def test_optional_wood_estimate_requires_all_inputs_and_is_bounded(self):
        inputs = dict(BASE_INPUTS)
        inputs.update({
            "baseline_wood_use_kg_per_day": 0.5,
            "wood_heating_value_kwh_per_kg": 4,
            "baseline_stove_efficiency_fraction": 0.25,
            "wood_mass_per_tree_equivalent_kg": 100,
        })
        result = calculate(**inputs)
        self.assertAlmostEqual(result["estimated_wood_use_avoided_kg_per_day"], 0.5)
        self.assertAlmostEqual(result["estimated_tree_equivalent_mass_units_per_day"], 0.005)

        inputs.pop("wood_heating_value_kwh_per_kg")
        with self.assertRaisesRegex(ValueError, "supplied together"):
            calculate(**inputs)

    def test_rejects_nonfinite_and_out_of_range_inputs(self):
        cases = [
            ("cooking_heat_kwh_per_day", float("nan")),
            ("thermal_retention_reduction_fraction", 1),
            ("induction_efficiency_fraction", 0),
            ("battery_capacity_kwh", -1),
            ("battery_autonomy_days", 0),
            ("peak_sun_hours_per_day", 0),
            ("pv_system_efficiency_fraction", 1.1),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                inputs = dict(BASE_INPUTS)
                inputs[field] = value
                with self.assertRaises(ValueError):
                    calculate(**inputs)

    def test_cli_emits_json_estimates(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), *CLI_ARGS],
            text=True,
            capture_output=True,
            check=True,
        )
        result = json.loads(proc.stdout)
        self.assertAlmostEqual(result["estimated_induction_electricity_demand_kwh_per_day"], 5)
        self.assertIn("warnings", result)
        self.assertIn("do not build or modify battery packs", " ".join(result["warnings"]))

    def test_cli_requires_explicit_inputs(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT)],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("required", proc.stderr)
        self.assertEqual(proc.stdout, "")


if __name__ == "__main__":
    unittest.main()
