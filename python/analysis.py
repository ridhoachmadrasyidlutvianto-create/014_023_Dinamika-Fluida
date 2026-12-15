"""Pengolahan data simulasi, sensor virtual, regresi, dan ekspor.

Semua data yang dihasilkan modul ini berlabel DATA SIMULASI / SENSOR VIRTUAL.
Tidak ada data eksperimen fisik yang diklaim sebagai hasil kelompok.
"""
from __future__ import annotations
import csv
import json
import math
from pathlib import Path
from typing import Iterable
import numpy as np

from physics import (TankParameters, tank_area, orifice_area, emptying_constant,
                     emptying_time, analytical_height, integrate_height,
                     hydrostatic_pressure, torricelli_velocity, discharge,
                     convergence_study, variation_cases)

# Asumsi instrumen virtual ilustratif, bukan spesifikasi perangkat laboratorium.
SENSOR = {
    "pressure_range_kpa": 10.0,
    "sensor_voltage_zero_v": 0.5,
    "sensor_voltage_full_v": 4.5,
    "adc_reference_v": 5.0,
    "adc_bits": 10,
    "noise_sigma_counts": 1.0,
    "sampling_interval_s": 2.0,
    "regression_h_min_m": 0.050,
    "virtual_runs": 3,
    "seeds": [42, 43, 44],
}


def sensor_pressure_per_count_pa() -> float:
    counts = 2**SENSOR["adc_bits"] - 1
    volts_per_count = SENSOR["adc_reference_v"] / counts
    volts_per_kpa = (SENSOR["sensor_voltage_full_v"] - SENSOR["sensor_voltage_zero_v"]) / SENSOR["pressure_range_kpa"]
    return volts_per_count / volts_per_kpa * 1000.0


def generate_virtual_level_run(p: TankParameters, seed: int,
                               interval_s: float = SENSOR["sampling_interval_s"]) -> list[dict[str, float]]:
    """Buat data h(t) dari model analitis -> transduser virtual -> ADC 10-bit.

    Linearitas 0,5--4,5 V untuk 0--10 kPa dipilih sebagai asumsi sensor virtual.
    Noise Gaussian 1 hitungan ADC dan kuantisasi ADC diterapkan secara eksplisit.
    """
    if interval_s <= 0:
        raise ValueError("Interval sampling harus positif.")
    t_empty = emptying_time(p)
    n = int(math.floor(t_empty / interval_s))
    times = np.arange(n + 1, dtype=float) * interval_s
    if times[-1] < t_empty:
        times = np.append(times, t_empty)
    h_true = np.asarray(analytical_height(p, times), dtype=float)
    p_pa = p.density_kg_m3 * p.gravity_m_s2 * h_true
    p_kpa = p_pa / 1000.0
    v_zero = SENSOR["sensor_voltage_zero_v"]
    v_span_per_kpa = ((SENSOR["sensor_voltage_full_v"] - v_zero) / SENSOR["pressure_range_kpa"])
    v_ideal = v_zero + v_span_per_kpa * p_kpa
    adc_max = 2**SENSOR["adc_bits"] - 1
    rng = np.random.default_rng(seed)
    adc_float = (v_ideal / SENSOR["adc_reference_v"]) * adc_max
    adc_noisy = adc_float + rng.normal(0.0, SENSOR["noise_sigma_counts"], size=len(times))
    adc_counts = np.clip(np.rint(adc_noisy), 0, adc_max).astype(int)
    v_measured = adc_counts / adc_max * SENSOR["adc_reference_v"]
    p_measured_pa = np.clip((v_measured - v_zero) / v_span_per_kpa, 0.0,
                            SENSOR["pressure_range_kpa"] * 1000.0) * 1000.0
    h_measured = p_measured_pa / (p.density_kg_m3 * p.gravity_m_s2)

    rows = []
    for i in range(len(times)):
        rows.append({
            "time_s": float(times[i]),
            "height_true_mm": float(h_true[i] * 1000.0),
            "pressure_true_pa": float(p_pa[i]),
            "voltage_ideal_v": float(v_ideal[i]),
            "adc_counts": int(adc_counts[i]),
            "voltage_measured_v": float(v_measured[i]),
            "pressure_measured_pa": float(p_measured_pa[i]),
            "height_measured_mm": float(h_measured[i] * 1000.0),
        })
    return rows


def fit_virtual_level_run(rows: list[dict[str, float]], p: TankParameters,
                          h_min_m: float = SENSOR["regression_h_min_m"]) -> dict[str, float]:
    if h_min_m < 0:
        raise ValueError("Batas regresi h_min tidak boleh negatif.")
    t = np.asarray([r["time_s"] for r in rows], dtype=float)
    h = np.asarray([r["height_measured_mm"] / 1000.0 for r in rows], dtype=float)
    mask = (h >= h_min_m) & (t <= 0.90 * emptying_time(p))
    if int(np.sum(mask)) < 5:
        raise ValueError("Titik data yang tersisa untuk regresi kurang dari lima.")
    tx = t[mask]
    y = np.sqrt(h[mask])
    coeff, cov = np.polyfit(tx, y, 1, cov=True)
    slope, intercept = map(float, coeff)
    y_fit = slope * tx + intercept
    resid = y - y_fit
    ss_res = float(np.sum(resid**2))
    ss_tot = float(np.sum((y - np.mean(y))**2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    u_slope = math.sqrt(max(0.0, float(cov[0, 0])))
    u_intercept = math.sqrt(max(0.0, float(cov[1, 1])))
    k_fit = -2.0 * slope
    cd_fit = k_fit * tank_area(p) / (orifice_area(p) * math.sqrt(2.0 * p.gravity_m_s2))
    h0_fit = intercept**2
    u_h0_fit = 2.0 * abs(intercept) * u_intercept
    u_k_fit = 2.0 * u_slope

    # Asumsi ketidakpastian geometri simulasi (batas rectangular): Dt +/-0,5 mm;
    # d0 +/-0,1 mm. Nilai ini bukan sertifikat alat fisik.
    u_dt = 0.5e-3 / math.sqrt(3.0)
    u_d0 = 0.1e-3 / math.sqrt(3.0)
    u_cd_slope = abs(cd_fit) * (u_k_fit / abs(k_fit))
    u_cd_dt = abs(cd_fit) * 2.0 * u_dt / p.tank_diameter_m
    u_cd_d0 = abs(cd_fit) * 2.0 * u_d0 / p.orifice_diameter_m
    u_cd = math.sqrt(u_cd_slope**2 + u_cd_dt**2 + u_cd_d0**2)

    return {
        "slope_sqrt_m_per_s": slope,
        "intercept_sqrt_m": intercept,
        "k_fit_sqrt_m_per_s": k_fit,
        "cd_fit": cd_fit,
        "u_cd_fit": u_cd,
        "u_cd_slope": u_cd_slope,
        "u_cd_tank_geometry": u_cd_dt,
        "u_cd_orifice_geometry": u_cd_d0,
        "r_squared": r2,
        "h0_fit_mm": h0_fit * 1000.0,
        "u_h0_fit_mm": u_h0_fit * 1000.0,
        "points_used": int(np.sum(mask)),
        "points_excluded": int(len(rows) - np.sum(mask)),
        "h_min_mm": h_min_m * 1000.0,
        "rmse_sqrt_m": math.sqrt(float(np.mean(resid**2))),
    }


def write_csv(path: Path, rows: list[dict], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"Tidak ada data untuk ditulis ke {path}")
    fields = fieldnames or list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_dat(path: Path, columns: list[str], rows: Iterable[Iterable[float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write("# DATA SIMULASI PYTHON - bukan hasil eksperimen fisik\n")
        f.write("# " + " ".join(columns) + "\n")
        for row in rows:
            f.write(" ".join(f"{float(x):.10e}" for x in row) + "\n")


def build_project_outputs(output_dir: str | Path,
                          base: TankParameters | None = None) -> dict:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    data_dir = out / "data"
    data_dir.mkdir(exist_ok=True)
    p = base or TankParameters()
    p.validate()

    # Kurva dasar analitis dan integrator numerik pada 90% waktu kosong.
    dt = 1.0
    t_num, h_euler = integrate_height(p, dt, "euler", 0.90)
    _, h_rk4 = integrate_height(p, dt, "rk4", 0.90)
    h_exact_num = np.asarray(analytical_height(p, t_num))
    n_full = 601
    t_full = np.linspace(0.0, emptying_time(p), n_full)
    h_full = np.asarray(analytical_height(p, t_full))
    q_full = np.asarray([discharge(p, float(h)) for h in h_full])
    v_full = np.asarray([torricelli_velocity(p, float(h)) for h in h_full])

    write_dat(data_dir / "kurva_dasar.dat",
              ["t_s", "h_analitik_m", "h_euler_m", "h_rk4_m", "q_m3_s", "v_ideal_m_s"],
              zip(t_num, h_exact_num, h_euler, h_rk4,
                  [discharge(p, float(h)) for h in h_exact_num],
                  [torricelli_velocity(p, float(h)) for h in h_exact_num]))
    write_dat(data_dir / "kurva_debit_penuh.dat",
              ["t_s", "h_m", "q_m3_s", "v_ideal_m_s"],
              zip(t_full, h_full, q_full, v_full))

    diameter_rows, head_rows = variation_cases(p)
    write_csv(data_dir / "variasi_diameter.csv", diameter_rows)
    write_csv(data_dir / "variasi_head_awal.csv", head_rows)
    write_dat(data_dir / "variasi_diameter.dat",
              ["d0_mm", "v0_m_s", "Q0_L_s", "t_kosong_s"],
              ((r["orifice_diameter_mm"], r["initial_velocity_m_s"],
                r["initial_discharge_L_s"], r["emptying_time_s"]) for r in diameter_rows))
    write_dat(data_dir / "variasi_head_awal.dat",
              ["h0_mm", "v0_m_s", "Q0_L_s", "t_kosong_s"],
              ((r["initial_head_mm"], r["initial_velocity_m_s"],
                r["initial_discharge_L_s"], r["emptying_time_s"]) for r in head_rows))

    # Sensor virtual: tiga run terpisah, tiga seed yang terdokumentasi.
    sensor_summaries = []
    sensor_point_rows = []
    all_sensor_rows = []
    for run_index, seed in enumerate(SENSOR["seeds"], start=1):
        rows = generate_virtual_level_run(p, seed)
        for r in rows:
            r["run"] = run_index
        write_csv(data_dir / f"sensor_virtual_run_{run_index}.csv", rows)
        fit = fit_virtual_level_run(rows, p)
        fit["run"] = run_index
        fit["seed"] = seed
        sensor_summaries.append(fit)
        all_sensor_rows.extend(rows)
        for r in rows:
            h_m = r["height_measured_mm"] / 1000.0
            if h_m >= SENSOR["regression_h_min_m"] and r["time_s"] <= 0.90 * emptying_time(p):
                sensor_point_rows.append((r["time_s"], h_m, math.sqrt(h_m), run_index))
    write_csv(data_dir / "ringkasan_regresi_sensor_virtual.csv", sensor_summaries)
    write_dat(data_dir / "regresi_sensor_virtual.dat",
              ["t_s", "h_ukur_m", "sqrt_h_ukur", "run_id"], sensor_point_rows)
    mean_slope = float(np.mean([x["slope_sqrt_m_per_s"] for x in sensor_summaries]))
    mean_intercept = float(np.mean([x["intercept_sqrt_m"] for x in sensor_summaries]))
    t_fit = np.linspace(0.0, 0.90 * emptying_time(p), 200)
    write_dat(data_dir / "regresi_sensor_virtual_fit.dat",
              ["t_s", "sqrt_h_fit"],
              ((float(t), mean_slope * float(t) + mean_intercept) for t in t_fit))
    # Residual untuk run pertama agar pola sisa dapat diperiksa secara visual.
    first_run = generate_virtual_level_run(p, SENSOR["seeds"][0])
    fit_first = sensor_summaries[0]
    residual_rows = []
    for r in first_run:
        h_m = r["height_measured_mm"] / 1000.0
        if h_m >= SENSOR["regression_h_min_m"] and r["time_s"] <= 0.90 * emptying_time(p):
            residual = math.sqrt(h_m) - (fit_first["slope_sqrt_m_per_s"] * r["time_s"] + fit_first["intercept_sqrt_m"])
            residual_rows.append((r["time_s"], residual))
    write_dat(data_dir / "residual_sensor_virtual.dat", ["t_s", "residual_sqrt_h"], residual_rows)

    conv = convergence_study(p)
    write_csv(data_dir / "konvergensi.csv", conv)
    write_dat(data_dir / "konvergensi.dat",
              ["dt_s", "galat_euler_m", "orde_euler", "galat_rk4_m", "orde_rk4"],
              ((r["dt_s"], r["euler_max_error_m"], r["euler_order"],
                r["rk4_max_error_m"], r["rk4_order"]) for r in conv))

    # Neraca ketidakpastian waktu pengosongan: masukan virtual dan independen.
    # Batas rectangular asumsi: Dt +/-0,5 mm; d0 +/-0,1 mm; h0 +/-1 mm; Cd +/-0,01.
    u_dt = 0.5e-3 / math.sqrt(3.0)
    u_d0 = 0.1e-3 / math.sqrt(3.0)
    u_h0 = 1.0e-3 / math.sqrt(3.0)
    u_cd = 0.01 / math.sqrt(3.0)
    t0 = emptying_time(p)
    rel_terms = {
        "D_t": 2.0 * u_dt / p.tank_diameter_m,
        "d_0": 2.0 * u_d0 / p.orifice_diameter_m,
        "h_0": 0.5 * u_h0 / p.initial_head_m,
        "C_d": u_cd / p.discharge_coefficient,
    }
    rel_uc = math.sqrt(sum(v*v for v in rel_terms.values()))
    uncertainty_rows = []
    for key, value in rel_terms.items():
        uncertainty_rows.append({"komponen": key, "kontribusi_relatif": value,
                                 "kontribusi_varians_persen": (value*value)/(rel_uc*rel_uc)*100.0})
    write_csv(data_dir / "anggaran_ketidakpastian_waktu.csv", uncertainty_rows)

    # Ringkasan proyek lengkap untuk pembuatan laporan/pemeriksaan mandiri.
    fit_mean = float(np.mean([x["cd_fit"] for x in sensor_summaries]))
    fit_sd = float(np.std([x["cd_fit"] for x in sensor_summaries], ddof=1))
    mean_r2 = float(np.mean([x["r_squared"] for x in sensor_summaries]))
    mean_h0 = float(np.mean([x["h0_fit_mm"] for x in sensor_summaries]))
    mean_u_h0 = float(np.mean([x["u_h0_fit_mm"] for x in sensor_summaries]))
    summary = {
        "status": "SIMULASI NUMERIK DAN SENSOR VIRTUAL; BUKAN DATA EKSPERIMEN FISIK",
        "base_parameters": {
            "tank_diameter_mm": p.tank_diameter_m * 1000.0,
            "orifice_diameter_mm": p.orifice_diameter_m * 1000.0,
            "initial_head_mm": p.initial_head_m * 1000.0,
            "Cd_input": p.discharge_coefficient,
            "density_kg_m3": p.density_kg_m3,
            "gravity_m_s2": p.gravity_m_s2,
        },
        "base_results": {
            "tank_area_m2": tank_area(p),
            "orifice_area_m2": orifice_area(p),
            "initial_pressure_pa": hydrostatic_pressure(p, p.initial_head_m),
            "initial_velocity_m_s": torricelli_velocity(p, p.initial_head_m),
            "initial_discharge_L_s": discharge(p, p.initial_head_m) * 1000.0,
            "k_sqrt_m_s": emptying_constant(p),
            "emptying_time_s": t0,
        },
        "sensor_virtual": {
            "model": "0,5-4,5 V untuk 0-10 kPa; ADC 10-bit; noise Gaussian 1 count; sample 2 s",
            "seeds": SENSOR["seeds"],
            "regression_h_min_mm": SENSOR["regression_h_min_m"] * 1000.0,
            "Cd_mean": fit_mean,
            "Cd_run_standard_deviation": fit_sd,
            "mean_R2": mean_r2,
            "mean_h0_fit_mm": mean_h0,
            "mean_u_h0_fit_mm": mean_u_h0,
            "runs": sensor_summaries,
        },
        "uncertainty_time_emptying": {
            "relative_standard_uncertainty": rel_uc,
            "standard_uncertainty_s": t0 * rel_uc,
            "terms_relative": rel_terms,
            "budget": uncertainty_rows,
            "assumption": "batas rectangular virtual; bukan spesifikasi alat nyata",
        },
        "convergence": conv,
        "diameter_variations": diameter_rows,
        "initial_head_variations": head_rows,
        "sensor_model": SENSOR,
    }
    (out / "ringkasan_hasil.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary
