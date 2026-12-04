import json
import subprocess
import sys
import unittest
from pathlib import Path

from mountain_oscillator import calculate


SCRIPT = Path(__file__).with_name("mountain_oscillator.py")
INPUTS = {
    "arm_length_m": 1,
    "arm_loads_kg": [10, 10, 10],
    "phase_deg": 0,
    "samples": 12,
    "cascade_heads_m": [1, 2],
    "stream_flow_l_s": 10,
    "tap_fraction": 0.2,
    "efficiency": 0.5,
    "delivery_head_m": 6,
    "target_flow_l_s": 0.5,
    "drive_piston_diameter_mm": 300,
    "delivery_plunger_diameter_mm": 75,
}


class MountainOscillatorTests(unittest.TestCase):
    def test_equal_loads_cancel_at_every_sample(self):
        result = calculate(**INPUTS)
        for sample in result["torque_sweep"]:
            self.assertAlmostEqual(sample["net_torque_nm"], 0, places=10)

    def test_single_load_sweep_and_phase(self):
        result = calculate(**dict(INPUTS, arm_loads_kg=[10, 0, 0], samples=4, phase_deg=0))
        net = [sample["net_torque_nm"] for sample in result["torque_sweep"]]
        for actual, expected in zip(net, [-98.0665, 0, 98.0665, 0]):
            self.assertAlmostEqual(actual, expected)
        phased = calculate(**dict(INPUTS, arm_loads_kg=[10, 0, 0], samples=1, phase_deg=180))
        self.assertAlmostEqual(phased["torque_sweep"][0]["net_torque_nm"], 98.0665)

    def test_energy_ceiling_and_piston_tradeoff(self):
        result = calculate(**INPUTS)
        hydraulic = result["hydraulics"]
        self.assertAlmostEqual(hydraulic["drive_static_pressure_pa"], 29419.95)
        self.assertAlmostEqual(hydraulic["delivery_static_pressure_pa"], 58839.9)
        self.assertAlmostEqual(hydraulic["ideal_available_gravitational_power_w"], 58.8399)
        self.assertAlmostEqual(hydraulic["energy_limited_delivery_flow_l_s"], 0.5)
        self.assertTrue(hydraulic["target_within_energy_limit"])
        self.assertFalse(calculate(**dict(INPUTS, target_flow_l_s=0.51))["hydraulics"]["target_within_energy_limit"])
        piston = result["ideal_piston_comparison"]
        self.assertEqual(piston["drive_to_delivery_force_ratio_at_equal_pressure"], 16)
        self.assertEqual(piston["delivery_to_drive_displacement_and_flow_ratio_at_equal_stroke"], 1 / 16)
        self.assertEqual(calculate(**dict(INPUTS, efficiency=0))["hydraulics"]["energy_limited_delivery_flow_l_s"], 0)

    def test_invalid_inputs(self):
        cases = [
            ("arm_length_m", 0), ("arm_loads_kg", [1, -1, 1]),
            ("arm_loads_kg", [1, 1]), ("phase_deg", float("nan")),
            ("samples", 0), ("samples", 1.5), ("cascade_heads_m", []),
            ("cascade_heads_m", [0]), ("cascade_heads_m", [1, -1]),
            ("stream_flow_l_s", -1), ("tap_fraction", 1.1),
            ("efficiency", -0.1), ("delivery_head_m", 0),
            ("target_flow_l_s", -1), ("drive_piston_diameter_mm", 0),
            ("delivery_plunger_diameter_mm", float("inf")),
        ]
        for name, value in cases:
            with self.subTest(name=name, value=value):
                with self.assertRaises(ValueError):
                    calculate(**dict(INPUTS, **{name: value}))

    def test_cli_and_required_inputs(self):
        args = [
            "--arm-length-m", "1", "--arm-loads-kg", "10", "10", "10",
            "--phase-deg", "0", "--samples", "1", "--cascade-heads-m", "1", "2",
            "--stream-flow-l-s", "10", "--tap-fraction", "0.2", "--efficiency", "0.5",
            "--delivery-head-m", "6", "--target-flow-l-s", "0.5",
            "--drive-piston-diameter-mm", "300", "--delivery-plunger-diameter-mm", "75",
        ]
        proc = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=True)
        self.assertIn("Conceptual", json.loads(proc.stdout)["description"])
        bad = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("required", bad.stderr)
        self.assertEqual(bad.stdout, "")


if __name__ == "__main__":
    unittest.main()
