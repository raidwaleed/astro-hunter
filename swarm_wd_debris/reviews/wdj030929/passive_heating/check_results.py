"""Check the derived tables offline with Python's standard library."""
import csv
import json
from math import hypot, isclose, log10, sqrt
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PARAMS = json.loads((HERE / "parameters.json").read_text())


def table(name):
    with (HERE / "results" / (name + ".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def near(x, y):
    if not isclose(float(x), float(y), rel_tol=1e-8, abs_tol=1e-10):
        raise ValueError(f"{x} and {y} disagree")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pairs():
    all_rows = table("short_pairs")
    clean = []
    triples = 0
    require(len({(r["id1"], r["id2"]) for r in all_rows}) == len(all_rows), "duplicate pair")
    for r in all_rows:
        dt = (float(r["time2"]) - float(r["time1"])) * 1440
        near(r["dt_min"], dt)
        require(0 < dt <= 360, "invalid time interval")
        complete = all(r["delta_" + b] for b in ("G", "BP", "RP"))
        require(complete == (r["all_three"] == "True"), "bad band flag")
        for band in ("G", "BP", "RP"):
            if r["ratio_" + band]:
                near(r["delta_mag_" + band], -2.5 * log10(float(r["ratio_" + band])))
        if complete:
            triples += 1
            near(r["change_BP_minus_RP"], float(r["delta_mag_BP"]) - float(r["delta_mag_RP"]))
            if int(r["noisy_count"]) == 0:
                clean.append(r)
    require((len(all_rows), triples, len(clean)) == (15, 7, 2), "unexpected selection")
    best = max(clean, key=lambda r: abs(float(r["delta_G"])))
    near(best["delta_G"], 998.66751 - 676.18943)
    near(best["sigma_G"], hypot(6.3858365, 8.0659418))
    field = [x for x in table("field_pairs") if x["target_time"] == best["time1"]]
    for r in field:
        near(r["delta_mag"], float(r["G2"]) - float(r["G1"]))
    target, = [r for r in field if r["is_target"] == "True"]
    require(target["Source"] == PARAMS["gf"]["GaiaEDR3"], "wrong Gaia source")
    require(abs(float(target["delta_mag"]) - float(best["delta_mag_G"])) < 1e-5, "magnitude mismatch")
    controls = [float(r["delta_mag"]) for r in field if r["is_target"] == "False"]
    require(len(controls) == 8, "unexpected comparison count")
    print(f"15 pairs, 7 three-band, 2 without G scatter flags. Median of 8 controls {median(controls):+.5f} mag")
    return best


def optical(best):
    r, = table("limit")
    require((r["id1"], r["id2"]) == (best["id1"], best["id2"]), "different pair")
    near(r["pair_delta_G"], best["delta_G"])
    near(r["formal_error"], best["sigma_G"])
    q = float(r["q_max"])
    a = float(r["L1_over_a_upper"])
    require(-q / a**2 + 1 / (1-a)**2 + (1+q)*a - 1 > 0, "L1 bound too small")
    x = a + float(r["R1_over_a_upper"])
    # Rationalized solid-angle formula avoids subtracting nearby numbers.
    fraction = x**2 / (2 * (1 + sqrt(1 - x*x)))
    near(fraction, r["fraction_upper"])
    response = float(r["response_upper"])
    require(0 < float(r["response_from_curve"]) < response, "response bound")
    limit = 4 * fraction * response * float(r["fbol_upper_W_m2"])
    near(limit, r["G_ceiling_e_s"])
    near(abs(float(best["delta_G"])) / (4 * fraction * response), r["required_fbol_W_m2"])
    grid = table("power_grid")
    require(len(grid) == 216, "incomplete power grid")
    for t in grid:
        v = float(t["q"])
        u = float(t["rL1_over_a"])
        near(v / u**2 + 1, 1 / (1-u)**2 + (1+v)*u)
        near(float(t["G_limit_e_s"]) * float(t["ratio_to_max"]), abs(float(best["delta_G"])))
        if t["model"] in ("H", "He") and v <= q and float(t["period_min"]) >= float(r["period_min_floor"]):
            require(float(t["G_limit_e_s"]) <= limit, "reference row exceeds envelope")
    print(f"Selected change {float(best['delta_G']):.2f} e-/s, conditional ceiling {limit:.2f} e-/s")


def infrared():
    sky = table("sky_predictions")
    require(len(sky) == 16, "incomplete position forecasts")
    for r in sky:
        near(r["motion"], hypot(float(r["motion_E"]), float(r["motion_N"])))
        near(r["fixed_separation"], hypot(float(r["fixed_E_corrected"]), float(r["fixed_N_corrected"])))
        near(r["motion"], float(r["lag_const_flux"]) + float(r["unresolved_shift_const_flux"]))
        near(r["predicted_Ks"], -2.5 * log10(float(r["potential_source_uJy"]) / (1e6*PARAMS["VK"]["zero_Jy"])))
    for r in table("sky_sensitivity"):
        near(float(r["mag_half"]) - float(r["mag_all"]), 2.5 * log10(2))
    grid = table("conditional_grid")
    require(len(grid) == 180, "incomplete colour grid")
    for r in grid:
        near(r["W2_minus_limit"], float(r["W2_ex"]) - float(r["max_W2_at_W1"]))
        expected = float(r["period_min"]) * (float(r["equivalent_Rsun"]) / float(r["lobe_Rsun"]))**1.5
        near(r["min_period_minutes"], expected)
    base = table("conditional_central")
    require(len(base) == 5 and all(r in grid for r in base), "central scenarios missing")
    caps = {r["scenario"]: float(r["W2_minus_limit"]) for r in base}
    require(caps["AllWISE"] > 0 > caps["AllWISE_fainter_W2_1sigma"], "sensitivity example failed")
    print("Ks geometry and WISE sensitivity checks passed.")


if __name__ == "__main__":
    optical(pairs())
    infrared()
