"""Aplikasi Tank Drainage Simulator - Fisika Terapan.

Cara pakai:
    python main.py                 # membuka antarmuka Tkinter
    python main.py --export        # menghasilkan CSV/DAT/JSON di output/
    python main.py --self-test     # uji cepat model dan pengolahan

Hanya memerlukan Python, NumPy, dan Tkinter (Tkinter biasanya sudah termasuk Python).
"""
from __future__ import annotations
import argparse
import math
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

import numpy as np
from physics import (TankParameters, tank_area, orifice_area, hydrostatic_pressure,
                     torricelli_velocity, discharge, emptying_constant,
                     emptying_time, analytical_height, integrate_height,
                     convergence_study, variation_cases)
from analysis import build_project_outputs, fit_virtual_level_run, generate_virtual_level_run

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"


def self_test() -> None:
    p = TankParameters()
    p.validate()
    assert math.isclose(tank_area(p), math.pi * 0.3**2 / 4.0, rel_tol=1e-12)
    assert math.isclose(orifice_area(p), math.pi * 0.01**2 / 4.0, rel_tol=1e-12)
    assert math.isclose(torricelli_velocity(p, 0.6), math.sqrt(2*9.81*0.6), rel_tol=1e-12)
    assert math.isclose(emptying_time(p), 507.6997, rel_tol=2e-4)
    assert analytical_height(p, emptying_time(p)) == 0.0
    te, he = integrate_height(p, 1.0, "euler")
    tr, hr = integrate_height(p, 1.0, "rk4")
    assert len(te) > 10 and len(tr) > 10 and he[-1] >= 0 and hr[-1] >= 0
    conv = convergence_study(p)
    assert conv[-1]["rk4_max_error_m"] < conv[0]["rk4_max_error_m"]
    runs = [fit_virtual_level_run(generate_virtual_level_run(p, s), p) for s in (42, 43, 44)]
    assert all(0.55 < r["cd_fit"] < 0.70 for r in runs)
    d_rows, h_rows = variation_cases(p)
    assert len(d_rows) == 3 and len(h_rows) == 3
    assert d_rows[0]["emptying_time_s"] > d_rows[-1]["emptying_time_s"]
    assert h_rows[0]["emptying_time_s"] < h_rows[-1]["emptying_time_s"]
    print("SELF-TEST: 9 pemeriksaan dasar lulus.")
    print(f"Baseline t_kosong = {emptying_time(p):.3f} s; Q0 = {discharge(p, p.initial_head_m)*1000:.4f} L/s")
    print(f"Rata-rata Cd dari 3 run sensor virtual = {np.mean([r['cd_fit'] for r in runs]):.5f}")


class TankDrainageApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Tank Drainage Simulator | Fisika Terapan")
        self.root.geometry("1160x760")
        self.root.minsize(980, 650)
        self.latest_summary = None
        self.latest_p = TankParameters()

        outer = ttk.Frame(root, padding=12)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Tank Drainage Simulator", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(outer, text="Pemodelan pengosongan tangki silinder | Torricelli • Kontinuitas • Euler • RK4",
                  foreground="#526273").pack(anchor="w", pady=(0, 10))

        self.tabs = ttk.Notebook(outer)
        self.tabs.pack(fill="both", expand=True)
        self.tab_model = ttk.Frame(self.tabs, padding=10)
        self.tab_variation = ttk.Frame(self.tabs, padding=10)
        self.tab_verification = ttk.Frame(self.tabs, padding=10)
        self.tab_theory = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(self.tab_model, text="Model & Simulasi")
        self.tabs.add(self.tab_variation, text="Variasi Parameter")
        self.tabs.add(self.tab_verification, text="Verifikasi & Sensor Virtual")
        self.tabs.add(self.tab_theory, text="Persamaan & Asumsi")
        self._build_model_tab()
        self._build_variation_tab()
        self._build_verification_tab()
        self._build_theory_tab()
        self.status = tk.StringVar(value="Siap. Atur parameter lalu jalankan simulasi.")
        ttk.Label(outer, textvariable=self.status, relief="sunken", anchor="w", padding=5).pack(fill="x", pady=(8, 0))

    def _build_model_tab(self):
        pane = ttk.Panedwindow(self.tab_model, orient="horizontal")
        pane.pack(fill="both", expand=True)
        left = ttk.Frame(pane, padding=6)
        right = ttk.Frame(pane, padding=6)
        pane.add(left, weight=1)
        pane.add(right, weight=3)
        params = ttk.LabelFrame(left, text="Parameter masukan (satuan tampilan)", padding=10)
        params.pack(fill="x")
        self.vars = {}
        definitions = [
            ("Diameter tangki", "D_tank_mm", "300", "mm"),
            ("Diameter orifis", "d_orifice_mm", "10", "mm"),
            ("Tinggi awal air", "h0_mm", "600", "mm"),
            ("Koefisien debit", "Cd", "0.62", "-"),
            ("Rapat massa air", "rho", "998", "kg/m³"),
            ("Gravitasi", "g", "9.81", "m/s²"),
            ("Langkah waktu numerik", "dt", "1.0", "s"),
        ]
        for r, (label, key, default, unit) in enumerate(definitions):
            ttk.Label(params, text=label).grid(row=r, column=0, sticky="w", pady=3)
            var = tk.StringVar(value=default)
            self.vars[key] = var
            ttk.Entry(params, textvariable=var, width=14).grid(row=r, column=1, sticky="ew", padx=5, pady=3)
            ttk.Label(params, text=unit, foreground="#526273").grid(row=r, column=2, sticky="w")
        params.columnconfigure(1, weight=1)
        actions = ttk.Frame(left)
        actions.pack(fill="x", pady=8)
        ttk.Button(actions, text="Jalankan Simulasi", command=self.run_simulation).pack(fill="x", pady=2)
        ttk.Button(actions, text="Ekspor Seluruh Data", command=self.export_all).pack(fill="x", pady=2)
        ttk.Button(actions, text="Kembalikan Parameter Acuan", command=self.reset).pack(fill="x", pady=2)
        self.summary = tk.Text(left, height=13, wrap="word", font=("Consolas", 9), relief="solid", bd=1)
        self.summary.pack(fill="both", expand=True, pady=(4, 0))
        self.summary.insert("1.0", "Belum ada hasil. Tekan 'Jalankan Simulasi'.")
        self.summary.configure(state="disabled")

        graphbox = ttk.LabelFrame(right, text="Pratinjau kurva ketinggian air", padding=8)
        graphbox.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(graphbox, background="white", highlightthickness=1, highlightbackground="#cad3dd")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._draw_preview())
        self.preview = None

    def _build_variation_tab(self):
        note = ("Eksperimen numerik satu-faktor-pada-satu-waktu (OFAT). Setiap baris mengubah satu parameter, "
                "sedangkan parameter lain dipertahankan pada nilai acuan.")
        ttk.Label(self.tab_variation, text=note, wraplength=900).pack(anchor="w", pady=(0, 10))
        top = ttk.LabelFrame(self.tab_variation, text="Variasi diameter orifis (h0 tetap 600 mm)", padding=8)
        top.pack(fill="x", pady=5)
        cols = ("d", "v", "q", "t")
        self.tree_d = ttk.Treeview(top, columns=cols, show="headings", height=4)
        for c, h, w in [("d", "d0 (mm)", 120), ("v", "v0 (m/s)", 160), ("q", "Q0 (L/s)", 160), ("t", "t kosong (s)", 180)]:
            self.tree_d.heading(c, text=h); self.tree_d.column(c, width=w, anchor="center")
        self.tree_d.pack(fill="x")
        bottom = ttk.LabelFrame(self.tab_variation, text="Variasi tinggi awal (d0 tetap 10 mm)", padding=8)
        bottom.pack(fill="x", pady=5)
        self.tree_h = ttk.Treeview(bottom, columns=cols, show="headings", height=4)
        for c, h, w in [("d", "h0 (mm)", 120), ("v", "v0 (m/s)", 160), ("q", "Q0 (L/s)", 160), ("t", "t kosong (s)", 180)]:
            self.tree_h.heading(c, text=h); self.tree_h.column(c, width=w, anchor="center")
        self.tree_h.pack(fill="x")
        ttk.Label(self.tab_variation, text="Catatan: nilai parameter ini adalah variasi simulasi, bukan hasil perubahan alat fisik.",
                  foreground="#8a5a00").pack(anchor="w", pady=8)

    def _build_verification_tab(self):
        ttk.Label(self.tab_verification, text="Verifikasi numerik dibandingkan dengan solusi analitis; data level berasal dari sensor virtual.",
                  wraplength=900).pack(anchor="w", pady=(0, 8))
        self.verify_text = tk.Text(self.tab_verification, wrap="word", font=("Consolas", 10))
        self.verify_text.pack(fill="both", expand=True)
        self.verify_text.insert("1.0", "Jalankan simulasi untuk menampilkan hasil verifikasi dan regresi sensor virtual.\n\n"
                                "Sensor virtual: pemetaan tekanan 0–10 kPa menjadi 0,5–4,5 V; ADC 10-bit; derau 1 hitungan; sampling 2 s.\n"
                                "Model sensor ini merupakan asumsi pembelajaran, bukan spesifikasi atau sertifikat kalibrasi perangkat fisik.")

    def _build_theory_tab(self):
        theory = (
            "RANTAI MODEL FISIKA\n\n"
            "1. Tekanan hidrostatika: p_g = rho g h\n"
            "2. Kecepatan ideal Torricelli: v = sqrt(2 g h)\n"
            "3. Luas orifis: A0 = pi d0^2 / 4\n"
            "4. Debit aktual: Q = Cd A0 sqrt(2 g h)\n"
            "5. Kontinuitas tangki: At dh/dt = -Q\n"
            "6. ODE pengosongan: dh/dt = -k sqrt(h)\n"
            "   k = (Cd A0 / At) sqrt(2g)\n"
            "7. Solusi analitis: h(t) = [sqrt(h0) - k t/2]^2, dibatasi h >= 0\n"
            "8. Waktu kosong: t_kosong = 2 sqrt(h0)/k\n\n"
            "ASUMSI MODEL\n"
            "- Tangki silinder vertikal, luas penampang tetap, dan bagian atas terbuka ke atmosfer.\n"
            "- Air dianggap takmampat dengan rapat massa konstan.\n"
            "- Bernoulli diterapkan secara kuasi-tunak pada setiap saat.\n"
            "- Kecepatan permukaan diabaikan karena At jauh lebih besar daripada A0.\n"
            "- Koefisien debit Cd dianggap konstan pada rentang simulasi.\n"
            "- Tidak dimodelkan: dinamika pembukaan katup, aerasi, vortex, perubahan Cd terhadap Reynolds, dan efek meniskus.\n\n"
            "STATUS DATA\n"
            "Seluruh data utama dibuat secara deterministik/terkendali oleh model Python. Data sensor adalah sensor virtual.\n"
            "Tidak ada klaim bahwa data tersebut berasal dari eksperimen fisik kelompok.\n\n"
            "VERIFIKASI VS VALIDASI\n"
            "Euler/RK4 dibandingkan dengan solusi analitis untuk memverifikasi implementasi numerik.\n"
            "Tanpa pengukuran nyata, validasi terhadap tandon fisik belum dilakukan."
        )
        box = tk.Text(self.tab_theory, wrap="word", font=("Segoe UI", 10))
        box.pack(fill="both", expand=True)
        box.insert("1.0", theory)
        box.configure(state="disabled")

    def _parameters(self) -> TankParameters:
        try:
            p = TankParameters(
                tank_diameter_m=float(self.vars["D_tank_mm"].get()) / 1000.0,
                orifice_diameter_m=float(self.vars["d_orifice_mm"].get()) / 1000.0,
                initial_head_m=float(self.vars["h0_mm"].get()) / 1000.0,
                discharge_coefficient=float(self.vars["Cd"].get()),
                density_kg_m3=float(self.vars["rho"].get()),
                gravity_m_s2=float(self.vars["g"].get()),
            )
            p.validate()
            dt = float(self.vars["dt"].get())
            if not math.isfinite(dt) or dt <= 0:
                raise ValueError("Langkah waktu harus positif.")
            return p
        except ValueError as exc:
            raise ValueError(f"Input tidak valid: {exc}") from exc

    def run_simulation(self):
        try:
            p = self._parameters()
            self.latest_p = p
            self.latest_summary = build_project_outputs(OUTPUT, p)
            b = self.latest_summary["base_results"]
            s = self.latest_summary["sensor_virtual"]
            message = (
                "HASIL MODEL ANALITIS (BUKAN EKSPERIMEN FISIK)\n\n"
                f"Luas tangki At       : {tank_area(p):.6e} m2\n"
                f"Luas orifis A0       : {orifice_area(p):.6e} m2\n"
                f"Tekanan awal         : {b['initial_pressure_pa']:.2f} Pa\n"
                f"Kecepatan awal       : {b['initial_velocity_m_s']:.5f} m/s\n"
                f"Debit awal           : {b['initial_discharge_L_s']:.5f} L/s\n"
                f"Konstanta k          : {b['k_sqrt_m_s']:.7f} m^0.5/s\n"
                f"Waktu kosong         : {b['emptying_time_s']:.3f} s\n\n"
                "HASIL SENSOR VIRTUAL\n"
                f"Cd input             : {p.discharge_coefficient:.5f}\n"
                f"Rata-rata Cd regresi : {s['Cd_mean']:.5f}\n"
                f"Simpangan antar-run  : {s['Cd_run_standard_deviation']:.5f}\n"
                f"Rata-rata R2         : {s['mean_R2']:.6f}\n"
                f"h0 hasil regresi     : {s['mean_h0_fit_mm']:.2f} mm\n\n"
                "Data disimpan pada folder output/data."
            )
            self._set_text(self.summary, message)
            d_rows, h_rows = variation_cases(p)
            self._fill_tree(self.tree_d, d_rows, "orifice_diameter_mm")
            self._fill_tree(self.tree_h, h_rows, "initial_head_mm")
            self._update_verification()
            self.preview = (p, float(self.vars["dt"].get()))
            self._draw_preview()
            self.status.set("Simulasi selesai; berkas CSV, DAT, dan JSON telah diperbarui di output/.")
        except Exception as exc:
            messagebox.showerror("Simulasi gagal", str(exc))
            self.status.set("Simulasi gagal. Periksa parameter masukan.")

    def _fill_tree(self, tree, rows, first_key):
        for item in tree.get_children():
            tree.delete(item)
        for row in rows:
            tree.insert("", "end", values=(f"{row[first_key]:.1f}",
                                           f"{row['initial_velocity_m_s']:.4f}",
                                           f"{row['initial_discharge_L_s']:.5f}",
                                           f"{row['emptying_time_s']:.2f}"))

    def _update_verification(self):
        p = self.latest_p
        conv = convergence_study(p)
        sensor = self.latest_summary["sensor_virtual"]
        lines = ["UJI KONVERGENSI (galat tinggi maksimum pada 0 sampai 0,9 t_kosong)",
                 "dt (s) | galat Euler (mm) | orde Euler | galat RK4 (mm) | orde RK4"]
        for r in conv:
            lines.append(f"{r['dt_s']:6.3f} | {r['euler_max_error_m']*1000:15.6e} | {r['euler_order']:10.3f} | {r['rk4_max_error_m']*1000:14.6e} | {r['rk4_order']:8.3f}")
        lines += ["", "REGRESI SENSOR VIRTUAL (3 seed)",
                  f"Cd input                 : {p.discharge_coefficient:.6f}",
                  f"Cd rata-rata hasil regresi: {sensor['Cd_mean']:.6f}",
                  f"Simpangan baku antar-run : {sensor['Cd_run_standard_deviation']:.6f}",
                  f"Rata-rata R2             : {sensor['mean_R2']:.6f}",
                  f"h0 hasil regresi         : {sensor['mean_h0_fit_mm']:.3f} mm",
                  f"u(h0) rata-rata regresi  : {sensor['mean_u_h0_fit_mm']:.3f} mm", "",
                  "CATATAN: sensor adalah model virtual; hasil ini memeriksa pemulihan parameter dalam simulasi,"]
        lines.append("bukan validasi terhadap sensor/tangki laboratorium.")
        self._set_text(self.verify_text, "\n".join(lines))

    def _draw_preview(self):
        if not hasattr(self, "canvas"):
            return
        self.canvas.delete("all")
        w = max(400, self.canvas.winfo_width())
        h = max(260, self.canvas.winfo_height())
        left, right, top, bottom = 65, w-25, 25, h-55
        self.canvas.create_line(left, top, left, bottom, fill="#263746", width=2)
        self.canvas.create_line(left, bottom, right, bottom, fill="#263746", width=2)
        self.canvas.create_text(left-32, top, text="h (m)", anchor="w", fill="#263746")
        self.canvas.create_text((left+right)/2, h-18, text="Waktu (s)", fill="#263746")
        if self.preview is None:
            self.canvas.create_text(w/2, h/2, text="Jalankan simulasi untuk menampilkan kurva", fill="#728195")
            return
        p, dt = self.preview
        tmax = emptying_time(p)
        ymax = p.initial_head_m
        self.canvas.create_text(left-8, bottom, text="0", anchor="e", fill="#526273")
        self.canvas.create_text(left-8, top, text=f"{ymax:.1f}", anchor="e", fill="#526273")
        self.canvas.create_text(left, bottom+18, text="0", anchor="n", fill="#526273")
        self.canvas.create_text(right, bottom+18, text=f"{tmax:.0f}", anchor="n", fill="#526273")

        def xy(t, level):
            return left + (right-left)*t/tmax, bottom - (bottom-top)*level/ymax
        tt = np.linspace(0, tmax, 240)
        hh = analytical_height(p, tt)
        pts = []
        for t, level in zip(tt, hh):
            x, y = xy(float(t), float(level)); pts.extend((x, y))
        self.canvas.create_line(*pts, fill="#1769aa", width=2.5, smooth=False)
        t_e, h_e = integrate_height(p, dt, "euler", 0.90)
        pts = []
        for t, level in zip(t_e, h_e):
            x, y = xy(float(t), float(level)); pts.extend((x, y))
        self.canvas.create_line(*pts, fill="#d97706", width=1.5)
        t_r, h_r = integrate_height(p, dt, "rk4", 0.90)
        pts = []
        for t, level in zip(t_r, h_r):
            x, y = xy(float(t), float(level)); pts.extend((x, y))
        self.canvas.create_line(*pts, fill="#16865c", width=1.5)
        self.canvas.create_line(right-270, top+8, right-240, top+8, fill="#1769aa", width=3)
        self.canvas.create_text(right-235, top+8, text="Analitis", anchor="w", fill="#263746")
        self.canvas.create_line(right-160, top+8, right-130, top+8, fill="#d97706", width=2)
        self.canvas.create_text(right-125, top+8, text="Euler", anchor="w", fill="#263746")
        self.canvas.create_line(right-70, top+8, right-40, top+8, fill="#16865c", width=2)
        self.canvas.create_text(right-35, top+8, text="RK4", anchor="w", fill="#263746")

    @staticmethod
    def _set_text(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def export_all(self):
        try:
            p = self._parameters()
            summary = build_project_outputs(OUTPUT, p)
            messagebox.showinfo("Ekspor selesai", f"Seluruh data simulasi berhasil diekspor ke:\n{OUTPUT}\n\nLihat README dan folder gnuplot untuk membuat grafik formal.")
            self.status.set("Ekspor selesai.")
        except Exception as exc:
            messagebox.showerror("Ekspor gagal", str(exc))

    def reset(self):
        defaults = {"D_tank_mm": "300", "d_orifice_mm": "10", "h0_mm": "600",
                    "Cd": "0.62", "rho": "998", "g": "9.81", "dt": "1.0"}
        for key, value in defaults.items():
            self.vars[key].set(value)
        self.status.set("Parameter acuan dipulihkan.")


def main():
    parser = argparse.ArgumentParser(description="Tank Drainage Simulator")
    parser.add_argument("--export", action="store_true", help="Ekspor seluruh keluaran simulasi tanpa membuka GUI.")
    parser.add_argument("--output", default=str(OUTPUT), help="Folder keluaran.")
    parser.add_argument("--self-test", action="store_true", help="Jalankan uji cepat model dan analisis.")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.export:
        result = build_project_outputs(args.output)
        print(f"Ekspor selesai: {args.output}")
        print(f"Waktu kosong baseline: {result['base_results']['emptying_time_s']:.3f} s")
        print(f"Cd input: {result['base_parameters']['Cd_input']:.4f}; Cd regresi virtual: {result['sensor_virtual']['Cd_mean']:.5f}")
    else:
        root = tk.Tk()
        TankDrainageApp(root)
        root.mainloop()


if __name__ == "__main__":
    main()
