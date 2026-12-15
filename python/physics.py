"""Model fisika pengosongan tangki silinder.

Semua besaran internal menggunakan SI: m, s, kg, Pa, m/s, dan m^3/s.
Model utama mengacu pada Persamaan (1.49) dan (1.50) Modul Mekanika Fluida Part 2.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np


@dataclass(frozen=True)
class TankParameters:
    tank_diameter_m: float = 0.300
    orifice_diameter_m: float = 0.010
    initial_head_m: float = 0.600
    discharge_coefficient: float = 0.620
    density_kg_m3: float = 998.0
    gravity_m_s2: float = 9.81

    def validate(self) -> None:
        values = {
            "diameter tangki": self.tank_diameter_m,
            "diameter orifis": self.orifice_diameter_m,
            "tinggi awal": self.initial_head_m,
            "rapat massa": self.density_kg_m3,
            "gravitasi": self.gravity_m_s2,
        }
        for name, value in values.items():
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{name} harus bernilai positif dan berhingga.")
        if self.orifice_diameter_m >= self.tank_diameter_m:
            raise ValueError("Diameter orifis harus lebih kecil daripada diameter tangki.")
        if not (0 < self.discharge_coefficient <= 1.0):
            raise ValueError("Koefisien debit Cd harus berada pada rentang 0 < Cd <= 1.")
        if (self.orifice_diameter_m / self.tank_diameter_m) > 0.1:
            raise ValueError("Rasio d0/Dt > 0,1 berada di luar asumsi tangki besar-orifis kecil.")


def tank_area(p: TankParameters) -> float:
    p.validate()
    return math.pi * p.tank_diameter_m**2 / 4.0


def orifice_area(p: TankParameters) -> float:
    p.validate()
    return math.pi * p.orifice_diameter_m**2 / 4.0


def hydrostatic_pressure(p: TankParameters, h_m: float) -> float:
    if h_m < 0 or not math.isfinite(h_m):
        raise ValueError("Tinggi air tidak boleh negatif atau tidak berhingga.")
    return p.density_kg_m3 * p.gravity_m_s2 * h_m


def torricelli_velocity(p: TankParameters, h_m: float) -> float:
    if h_m < 0 or not math.isfinite(h_m):
        raise ValueError("Tinggi air tidak boleh negatif atau tidak berhingga.")
    return math.sqrt(2.0 * p.gravity_m_s2 * h_m)


def discharge(p: TankParameters, h_m: float) -> float:
    return p.discharge_coefficient * orifice_area(p) * torricelli_velocity(p, h_m)


def emptying_constant(p: TankParameters) -> float:
    return (p.discharge_coefficient * orifice_area(p) / tank_area(p)) * math.sqrt(2.0 * p.gravity_m_s2)


def emptying_time(p: TankParameters) -> float:
    return 2.0 * math.sqrt(p.initial_head_m) / emptying_constant(p)


def analytical_height(p: TankParameters, t_s: float | np.ndarray) -> float | np.ndarray:
    """Solusi (1.50), dibatasi nol setelah waktu pengosongan."""
    t = np.asarray(t_s, dtype=float)
    if np.any(t < 0) or not np.all(np.isfinite(t)):
        raise ValueError("Waktu harus nonnegatif dan berhingga.")
    term = np.sqrt(p.initial_head_m) - 0.5 * emptying_constant(p) * t
    result = np.maximum(term, 0.0) ** 2
    if np.ndim(t_s) == 0:
        return float(result)
    return result


def integrate_height(p: TankParameters, dt_s: float, method: str,
                     stop_fraction: float = 0.90) -> tuple[np.ndarray, np.ndarray]:
    """Integrasi Euler/RK4 pada domain halus hingga stop_fraction*t_kosong.

    Konvergensi dinilai sebelum titik h=0 karena turunan sqrt(h) tidak mulus di batas
    pengosongan. Langkah disesuaikan agar titik akhir tepat berada pada batas evaluasi.
    """
    if dt_s <= 0 or not math.isfinite(dt_s):
        raise ValueError("Langkah waktu harus positif dan berhingga.")
    if not (0 < stop_fraction < 1):
        raise ValueError("stop_fraction harus berada antara 0 dan 1.")
    method = method.lower()
    if method not in {"euler", "rk4"}:
        raise ValueError("Metode hanya 'euler' atau 'rk4'.")

    h0 = p.initial_head_m
    k = emptying_constant(p)
    t_end = stop_fraction * emptying_time(p)
    n = max(1, int(math.ceil(t_end / dt_s)))
    dt = t_end / n
    times = np.linspace(0.0, t_end, n + 1)
    heights = np.empty(n + 1, dtype=float)
    heights[0] = h0

    def rhs(h: float) -> float:
        return -k * math.sqrt(max(0.0, h))

    for i in range(n):
        h = heights[i]
        if method == "euler":
            h_next = h + dt * rhs(h)
        else:
            k1 = rhs(h)
            k2 = rhs(max(0.0, h + 0.5 * dt * k1))
            k3 = rhs(max(0.0, h + 0.5 * dt * k2))
            k4 = rhs(max(0.0, h + dt * k3))
            h_next = h + dt * (k1 + 2*k2 + 2*k3 + k4) / 6.0
        heights[i + 1] = max(0.0, h_next)
    return times, heights


def convergence_study(p: TankParameters,
                      step_sizes_s: tuple[float, ...] = (4.0, 2.0, 1.0, 0.5, 0.25)) -> list[dict[str, float]]:
    rows: list[dict[str, float]] = []
    previous = {"euler": None, "rk4": None}
    for dt in step_sizes_s:
        row: dict[str, float] = {"dt_s": dt}
        for method in ("euler", "rk4"):
            t, h_num = integrate_height(p, dt, method, stop_fraction=0.90)
            h_exact = analytical_height(p, t)
            error = float(np.max(np.abs(h_num - h_exact)))
            row[f"{method}_max_error_m"] = error
            old = previous[method]
            row[f"{method}_order"] = (math.log(old / error, 2.0)
                                      if old is not None and error > 0 and old > 0 else float("nan"))
            previous[method] = error
        rows.append(row)
    return rows


def variation_cases(base: TankParameters) -> tuple[list[dict], list[dict]]:
    """Eksperimen numerik satu-faktor-pada-satu-waktu, sesuai rubrik E."""
    diameter_rows = []
    for d_mm in (8.0, 10.0, 12.0):
        p = TankParameters(base.tank_diameter_m, d_mm / 1000.0, base.initial_head_m,
                           base.discharge_coefficient, base.density_kg_m3, base.gravity_m_s2)
        diameter_rows.append({
            "orifice_diameter_mm": d_mm,
            "initial_velocity_m_s": torricelli_velocity(p, p.initial_head_m),
            "initial_discharge_L_s": discharge(p, p.initial_head_m) * 1000.0,
            "emptying_time_s": emptying_time(p),
        })

    height_rows = []
    for h_mm in (400.0, 500.0, 600.0):
        p = TankParameters(base.tank_diameter_m, base.orifice_diameter_m, h_mm / 1000.0,
                           base.discharge_coefficient, base.density_kg_m3, base.gravity_m_s2)
        height_rows.append({
            "initial_head_mm": h_mm,
            "initial_velocity_m_s": torricelli_velocity(p, p.initial_head_m),
            "initial_discharge_L_s": discharge(p, p.initial_head_m) * 1000.0,
            "emptying_time_s": emptying_time(p),
        })
    return diameter_rows, height_rows
