import subprocess
import sys
import unittest
from pathlib import Path

from bellows_aerator import calculate, calculate_cascade


SCRIPT = Path(__file__).with_name("bellows_aerator.py")
ARGS = [
    "--area-m2", "0.1", "--stroke-m", "0.2",
    "--cycles-per-min", "6", "--diffuser-depth-m", "1",
    "--pressure-losses-kpa", "2", "--water-mass-kg", "130",
    "--transfer-efficiency-percent", "10",
]
CASCADE_ARGS = [
    "--area-m2", "0.1", "--stroke-m", "0.2", "--cycles-per-min", "6",
    "--water-mass-kg", "130",
    "--stage", "Black", "1", "2", "50", "10",
    "--stage", "Blue", "0.5", "1", "30", "5",
    "--stage", "White", "0.2", "0.5", "20", "3",
    "--stage-hydraulics", "Black", "2", "1",
]


def stages():
    return [
        dict(name="Black", diffuser_depth_m=1, pressure_losses_kpa=2,
             air_allocation_percent=50, transfer_efficiency_percent=10,
             chamber_volume_m3=2, flow_m3_per_hour=1),
        dict(name="Blue", diffuser_depth_m=0.5, pressure_losses_kpa=1,
             air_allocation_percent=30, transfer_efficiency_percent=5),
        dict(name="White", diffuser_depth_m=0.2, pressure_losses_kpa=0.5,
             air_allocation_percent=20, transfer_efficiency_percent=3),
    ]


class BellowsCalculatorTests(unittest.TestCase):
    def test_sizing_and_oxygen_transfer(self):
        result = calculate(0.1, 0.2, 6, 1, 2, 130, 10)
        self.assertAlmostEqual(result["swept_air_l_per_cycle"], 20)
        self.assertAlmostEqual(result["required_gauge_pressure_kpa"], 11.80665)
        self.assertAlmostEqual(result["required_force_n"], 1180.665)
        self.assertAlmostEqual(result["minimum_water_mass_kg"], 1180.665 / 9.80665)
        self.assertAlmostEqual(result["applied_force_n"], 130 * 9.80665)
        self.assertAlmostEqual(result["available_pressure_kpa"], 12.748645)
        self.assertAlmostEqual(result["pressure_margin_kpa"], 12.748645 - 11.80665)
        self.assertAlmostEqual(
            result["ideal_discharge_air_l_per_cycle"], 20 * 101.325 / 113.13165
        )
        self.assertAlmostEqual(result["theoretical_oxygen_g_per_hour"], 2006.466, places=2)
        self.assertAlmostEqual(result["estimated_oxygen_transferred_g_per_hour"],
                               result["theoretical_oxygen_g_per_hour"] * 0.1)

    def test_zero_depth_losses_and_transfer(self):
        result = calculate(0.1, 0.2, 6, 0, 0, 0, 0)
        self.assertEqual(result["minimum_water_mass_kg"], 0)
        self.assertAlmostEqual(result["ideal_discharge_air_l_per_cycle"], 20)
        self.assertEqual(result["estimated_oxygen_transferred_g_per_hour"], 0)

    def test_full_transfer_and_ambient_conditions(self):
        baseline = calculate(0.1, 0.2, 6, 1, 2, 130, 100)
        lower_pressure = calculate(0.1, 0.2, 6, 1, 2, 130, 100, 50.6625)
        self.assertEqual(baseline["estimated_oxygen_transferred_g_per_hour"],
                         baseline["theoretical_oxygen_g_per_hour"])
        self.assertAlmostEqual(lower_pressure["theoretical_oxygen_g_per_hour"],
                               baseline["theoretical_oxygen_g_per_hour"] / 2)

    def test_cli_reports_estimate_not_concentration(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), *ARGS],
                              text=True, capture_output=True, check=True)
        self.assertIn("Estimated oxygen transferred (if pressure is adequate):", proc.stdout)
        self.assertIn("not measured dissolved oxygen concentration", proc.stdout)
        self.assertNotIn("WARNING:", proc.stdout)

    def test_pressure_threshold_and_shortfall(self):
        at_threshold = calculate(0.1, 0.2, 6, 1, 0, 100, 10)
        self.assertAlmostEqual(at_threshold["pressure_margin_kpa"], 0)
        proc = subprocess.run([sys.executable, str(SCRIPT), *ARGS, "--water-mass-kg", "0"],
                              text=True, capture_output=True, check=True)
        self.assertIn("WARNING: Available pressure is below required pressure", proc.stdout)
        self.assertIn("if pressure is adequate", proc.stdout)

    def test_api_rejects_invalid_values(self):
        for kwargs in ({"water_mass_kg": -1}, {"diffuser_depth_m": float("nan")},
                       {"transfer_efficiency_percent": 101}, {"air_temperature_c": -273.15}):
            values = dict(area_m2=0.1, stroke_m=0.2, cycles_per_min=6,
                          diffuser_depth_m=1, pressure_losses_kpa=2, water_mass_kg=130,
                          transfer_efficiency_percent=10)
            values.update(kwargs)
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                calculate(**values)

    def test_invalid_cli_inputs(self):
        invalid = [
            ("--area-m2", "0"), ("--stroke-m", "-1"),
            ("--cycles-per-min", "nan"), ("--diffuser-depth-m", "-1"),
            ("--pressure-losses-kpa", "inf"), ("--water-mass-kg", "-1"),
            ("--transfer-efficiency-percent", "101"),
            ("--transfer-efficiency-percent", "-1"), ("--ambient-pressure-kpa", "0"),
            ("--air-temperature-c", "-273.15"),
        ]
        for flag, value in invalid:
            with self.subTest(flag=flag, value=value):
                proc = subprocess.run([sys.executable, str(SCRIPT), *ARGS, flag, value],
                                      text=True, capture_output=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("error:", proc.stderr)

    def test_extreme_inputs_fail_instead_of_reporting_infinity(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), *ARGS, "--area-m2", "1e308"],
                              text=True, capture_output=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("error:", proc.stderr)

    def test_cascade_stages_allocation_and_retention(self):
        result = calculate_cascade(0.1, 0.2, 6, 130, stages())
        black, blue = result["stages"]["Black"], result["stages"]["Blue"]
        self.assertAlmostEqual(black["hydrostatic_pressure_kpa"], 9.80665)
        self.assertAlmostEqual(black["required_gauge_pressure_kpa"], 11.80665)
        self.assertAlmostEqual(black["minimum_water_mass_kg"], 1180.665 / 9.80665)
        self.assertAlmostEqual(black["swept_air_l_per_cycle"], 10)
        self.assertAlmostEqual(black["theoretical_oxygen_g_per_hour"], 2006.466 / 2, places=2)
        self.assertAlmostEqual(blue["estimated_oxygen_transferred_g_per_hour"],
                               2006.466377548083 * 0.3 * 0.05)
        self.assertAlmostEqual(black["hydraulic_retention_hours"], 2)
        self.assertNotIn("hydraulic_retention_hours", blue)
        self.assertTrue(result["header_pressure_sufficient"])

    def test_cascade_common_header_shortfall(self):
        result = calculate_cascade(0.1, 0.2, 6, 70, stages())
        self.assertFalse(result["header_pressure_sufficient"])
        self.assertFalse(result["stages"]["Black"]["pressure_sufficient"])
        self.assertTrue(result["stages"]["Blue"]["pressure_sufficient"])
        proc = subprocess.run([sys.executable, str(SCRIPT), *CASCADE_ARGS,
                               "--water-mass-kg", "70"],
                              text=True, capture_output=True, check=True)
        self.assertIn("WARNING: Available pressure is below the common header requirement", proc.stdout)
        self.assertIn("Black stage", proc.stdout)
        self.assertIn("Nominal hydraulic retention time: 2.000 hours", proc.stdout)
        self.assertIn("if pressure is adequate", proc.stdout)
        self.assertIn("not measured dissolved oxygen concentration", proc.stdout)

    def test_zero_allocation_and_inactive_high_pressure(self):
        values = stages()
        values[0]["air_allocation_percent"] = 0
        result = calculate_cascade(0.1, 0.2, 6, 70, values)
        self.assertTrue(result["header_pressure_sufficient"])
        self.assertEqual(result["stages"]["Black"]["theoretical_oxygen_g_per_hour"], 0)

    def test_cascade_invalid_inputs(self):
        values = stages()
        values[0]["air_allocation_percent"] = 51
        with self.assertRaises(ValueError):
            calculate_cascade(0.1, 0.2, 6, 130, values)
        for extra in (
            ["--stage", "Black", "1", "2", "1", "1"],
            ["--stage-hydraulics", "Blue", "1", "0"],
            ["--stage-hydraulics", "Black", "1", "1"],
            ["--diffuser-depth-m", "1"],
        ):
            with self.subTest(extra=extra):
                proc = subprocess.run([sys.executable, str(SCRIPT), *CASCADE_ARGS, *extra],
                                      text=True, capture_output=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("error:", proc.stderr)


if __name__ == "__main__":
    unittest.main()
