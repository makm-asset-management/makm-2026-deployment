"""Illustrative manifold and mineralization arithmetic; not validated design data."""


def murray_branch_diameter(parent_d_mm: float, branches: int = 2) -> float:
    return parent_d_mm / (branches ** (1.0 / 3.0))


def pressure_drop_comparison(
    flow_rate_lpm: float = 2.0,
    channel_d_mm: float = 1.0,
) -> dict:
    rho = 997.0
    area_m2 = 3.14159265 * ((channel_d_mm / 2000.0) ** 2)
    velocity_m_s = (flow_rate_lpm / 60000.0) / area_m2
    dynamic_head_pa = 0.5 * rho * (velocity_m_s**2)
    stages = 12
    dp_90_bar = (stages * 1.10 * dynamic_head_pa) / 100000.0
    dp_120_bar = (stages * 0.25 * dynamic_head_pa) / 100000.0
    savings_pct = ((dp_90_bar - dp_120_bar) / dp_90_bar) * 100.0
    return {
        "velocity_m_s": round(velocity_m_s, 3),
        "dp_90_deg_bar": round(dp_90_bar, 4),
        "dp_120_deg_bar": round(dp_120_bar, 4),
        "pressure_drop_saved_pct": round(savings_pct, 1),
    }


def co2_mineralization_mass_balance(co2_kg_per_hour: float = 10.0) -> dict:
    molar_ratio_lime = 74.09 / 44.01
    molar_ratio_chalk = 100.09 / 44.01
    lime_needed_kg = co2_kg_per_hour * molar_ratio_lime
    caco3_produced_kg = co2_kg_per_hour * molar_ratio_chalk
    return {
        "co2_captured_kg_hr": co2_kg_per_hour,
        "caoh2_required_kg_hr": round(lime_needed_kg, 2),
        "caco3_solid_output_kg_hr": round(caco3_produced_kg, 2),
    }


if __name__ == "__main__":
    print("=== Module 02: 120-Deg Murray's Law & CO2 Mineralization Calculator ===")
    child_diameter = murray_branch_diameter(parent_d_mm=2.0, branches=2)
    print(
        "Murray's Law Bifurcation "
        f"(2.00 mm parent -> 2 children): {child_diameter:.4f} mm each"
    )
    pressure = pressure_drop_comparison(flow_rate_lpm=1.5, channel_d_mm=1.0)
    print(
        f"12-Stage Manifold dP -> 90-deg: {pressure['dp_90_deg_bar']} bar | "
        f"120-deg: {pressure['dp_120_deg_bar']} bar "
        f"(Reduction: {pressure['pressure_drop_saved_pct']}%)"
    )
    chemistry = co2_mineralization_mass_balance(co2_kg_per_hour=25.0)
    print(
        "CO2 Mineralizer (25 kg/hr CO2) -> "
        f"Requires {chemistry['caoh2_required_kg_hr']} kg/hr Ca(OH)2 | "
        f"Produces {chemistry['caco3_solid_output_kg_hr']} kg/hr solid CaCO3"
    )
