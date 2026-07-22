# equation19_surface_states.py
# Berechnung der MOSFET Surface State Capacitance (Equation 19)
# Alle Surface-State-Parameter können auf 0 gesetzt werden.

import numpy as np
from scipy.constants import e, epsilon_0

# Materialkonstanten (Silizium)
epsilon_si = 11.7 * epsilon_0  # Dielektrizitätskonstante von Si [F/cm]
q = e  # Elementarladung [C]
ni = 1.5e10  # Intrinsic Carrier Concentration [cm^-3]


def calculate_capacitance(
    N_A=1e16,          # Akzeptor-Dotierung [cm^-3]
    T=300,             # Temperatur [K]
    phi_ms=0.0,        # Metall-Halbleiter-Arbeitsfunktion [V]
    C_ox=3.45e-8,      # Oxid-Kapazität [F/cm²]
    D_it=1e10,         # Interface State Density [cm^-2 eV^-1] (kann auf 0 gesetzt werden)
    E_g=1.12,          # Bandlücke Si [eV]
    C_ss=1e-7,         # Surface State Capacitance [F/cm²] (kann auf 0 gesetzt werden)
    V_G=0.0            # Gate-Spannung [V]
):
    """
    Berechnet die Gesamtkapazität eines MOSFETs inkl. Surface States.
    Equation 19: C_total = (C_ox * C_s) / (C_ox + C_s) + C_ss
    wobei C_s die Halbleiter-Kapazität ist.
    
    Args:
        N_A: Akzeptor-Dotierung [cm^-3]
        T: Temperatur [K]
        phi_ms: Metall-Halbleiter-Arbeitsfunktion [V]
        C_ox: Oxid-Kapazität [F/cm²]
        D_it: Interface State Density [cm^-2 eV^-1] (kann 0 sein)
        E_g: Bandlücke [eV]
        C_ss: Surface State Capacitance [F/cm²] (kann 0 sein)
        V_G: Gate-Spannung [V]
    
    Returns:
        dict: Enthält C_s, C_ox, C_ss, C_total, phi_s, phi_F
    """
    # Thermische Spannung [V]
    V_T = (8.617e-5 * T)  # k_B in [eV/K] * T [K] -> V
    
    # Fermi-Potential (für p-Typ)
    phi_F = V_T * np.log(N_A / ni)
    
    # Oberflächenpotential (vereinfacht)
    phi_s = 2 * phi_F * (1 + np.sqrt(1 + (V_G - phi_ms) / (2 * phi_F)))
    
    # Halbleiter-Kapazität (Depletionsnäherung)
    C_s = np.sqrt(2 * q * epsilon_si * N_A * phi_s) / phi_s
    
    # Gesamtkapazität (Equation 19)
    C_total = (C_ox * C_s) / (C_ox + C_s) + C_ss
    
    return {
        "C_s": C_s,
        "C_ox": C_ox,
        "C_ss": C_ss,
        "C_total": C_total,
        "phi_s": phi_s,
        "phi_F": phi_F,
        "D_it": D_it
    }


if __name__ == "__main__":
    # Beispiel 1: C_ss auf 0 setzen
    result_zero_ss = calculate_capacitance(C_ss=0.0, D_it=0.0)
    print("=== Beispiel 1: C_ss = 0, D_it = 0 ===")
    print(f"C_total: {result_zero_ss['C_total']:.2e} F/cm²")
    print(f"C_s: {result_zero_ss['C_s']:.2e} F/cm²")
    print(f"C_ss: {result_zero_ss['C_ss']:.2e} F/cm²")
    print(f"phi_s: {result_zero_ss['phi_s']:.3f} V")
    print()
    
    # Beispiel 2: Standardwerte
    result_standard = calculate_capacitance()
    print("=== Beispiel 2: Standardwerte ===")
    print(f"C_total: {result_standard['C_total']:.2e} F/cm²")
    print(f"C_s: {result_standard['C_s']:.2e} F/cm²")
    print(f"C_ss: {result_standard['C_ss']:.2e} F/cm²")
    print(f"phi_s: {result_standard['phi_s']:.3f} V")
    print()
    
    # Beispiel 3: Sweep über V_G
    V_G_values = np.linspace(-5, 5, 100)
    C_total_values = []
    for vg in V_G_values:
        res = calculate_capacitance(V_G=vg, C_ss=0.0)
        C_total_values.append(res['C_total'])
    
    print("=== Beispiel 3: C_total vs. V_G (C_ss=0) ===")
    for vg, ct in zip(V_G_values[::20], C_total_values[::20]):
        print(f"V_G = {vg:.1f} V -> C_total = {ct:.2e} F/cm²")
