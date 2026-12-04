import json
import subprocess
import sys
import unittest
from pathlib import Path

from kavera_screening import calculate


SCRIPT = Path(__file__).with_name("kavera_screening.py")
ARGS = [
    "--feed-mass-kg", "1000",
    "--soil-fraction", "0.6",
    "--moisture-fraction", "0.1",
    "--characterized-polymer-fraction", "0.2",
    "--measured-condensate-yield-kg-per-kg-polymer", "0.4",
    "--heat-removal-kj-per-kg-condensate", "500",
    "--cooling-water-delta-c", "10",
    "--characterized-residue-mass-kg", "500",
    "--user-selected-tea-rate-l-per-kg-residue", "0.1",
]


class ScreeningTests(unittest.TestCase):
    def test_calculations_and_json_output(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), *ARGS],
                              text=True, capture_output=True, check=True)
        result = json.loads(proc.stdout)
        self.assertEqual(set(result), {
            "input_feed_mass_kg", "soil_mass_kg", "moisture_mass_kg",
            "characterized_polymer_mass_kg", "unclassified_feed_mass_kg",
            "estimated_condensate_kg", "estimated_cooling_duty_kj",
            "estimated_cooling_water_kg", "characterized_residue_mass_kg",
            "calculated_compost_tea_volume_l", "warnings",
        })
        self.assertEqual(result["input_feed_mass_kg"], 1000)
        self.assertAlmostEqual(result["soil_mass_kg"], 600)
        self.assertAlmostEqual(result["moisture_mass_kg"], 100)
        self.assertAlmostEqual(result["characterized_polymer_mass_kg"], 200)
        self.assertAlmostEqual(result["unclassified_feed_mass_kg"], 100)
        self.assertAlmostEqual(result["estimated_condensate_kg"], 80)
        self.assertAlmostEqual(result["estimated_cooling_duty_kj"], 40000)
        self.assertAlmostEqual(result["estimated_cooling_water_kg"], 40000 / 4.186 / 10)
        self.assertEqual(result["characterized_residue_mass_kg"], 500)
        self.assertAlmostEqual(result["calculated_compost_tea_volume_l"], 50)
        self.assertEqual(result["warnings"], [
            "Screening estimates only; not equipment design or operating instructions.",
            "Estimated condensate is not identified or certified as fuel.",
            "Residue is not presumed plastic-free or safe for reuse; biological inoculation does not remove contaminants.",
            "Compost-tea rate is user-selected and is not a recommendation.",
            "Any actual process or residue reuse requires qualified review, representative characterization, emissions controls, fire/pressure safeguards, and applicable permits.",
        ])

    def test_zero_and_complete_fractions(self):
        result = calculate(1000, 0.8, 0.2, 0, 0, 0, 10, 0, 0)
        self.assertEqual(result["unclassified_feed_mass_kg"], 0)
        self.assertEqual(result["estimated_condensate_kg"], 0)
        self.assertEqual(result["estimated_cooling_water_kg"], 0)
        self.assertEqual(result["calculated_compost_tea_volume_l"], 0)

    def test_invalid_cli_values(self):
        cases = [
            ("--feed-mass-kg", "0"),
            ("--soil-fraction", "-0.1"),
            ("--moisture-fraction", "1.1"),
            ("--characterized-polymer-fraction", "0.4"),
            ("--measured-condensate-yield-kg-per-kg-polymer", "1.1"),
            ("--heat-removal-kj-per-kg-condensate", "-1"),
            ("--cooling-water-delta-c", "0"),
            ("--characterized-residue-mass-kg", "-1"),
            ("--user-selected-tea-rate-l-per-kg-residue", "-1"),
            ("--feed-mass-kg", "nan"),
            ("--cooling-water-delta-c", "inf"),
            ("--heat-removal-kj-per-kg-condensate", "1e308"),
        ]
        for flag, value in cases:
            with self.subTest(flag=flag, value=value):
                proc = subprocess.run([sys.executable, str(SCRIPT), *ARGS, flag, value],
                                      text=True, capture_output=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("error:", proc.stderr)
                self.assertEqual(proc.stdout, "")

    def test_all_inputs_required(self):
        proc = subprocess.run([sys.executable, str(SCRIPT)], text=True, capture_output=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("required", proc.stderr)


if __name__ == "__main__":
    unittest.main()
