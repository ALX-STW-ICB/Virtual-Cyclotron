"""
Virtual Cyclotron (Year 7 Physics)
----------------------------------
A friendly Streamlit app to explore atoms and a simple cyclotron.

Run locally:
  pip install streamlit numpy matplotlib
  streamlit run app.py

Author: ChatGPT (for Alex)
License: MIT
"""

import math
from dataclasses import dataclass
from typing import Tuple

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

# ────────────────────────────────────────────────────────────────────────────────
# CONSTANTS (SI units)
# ────────────────────────────────────────────────────────────────────────────────
ELEM_CHARGE = 1.602176634e-19   # C
M_ELECTRON  = 9.1093837015e-31  # kg
M_PROTON    = 1.67262192369e-27 # kg
M_NEUTRON   = 1.67492749804e-27 # kg
C           = 2.99792458e8      # m/s
PI          = math.pi

# ────────────────────────────────────────────────────────────────────────────────
# DATA CLASSES
# ────────────────────────────────────────────────────────────────────────────────
@dataclass
class Particle:
    name: str
    q: float    # charge (C)
    m: float    # mass (kg)
    color: str

PARTICLE_PRESETS = {
    "Electron": Particle("Electron", -ELEM_CHARGE, M_ELECTRON, "tab:blue"),
    "Proton":   Particle("Proton",    +ELEM_CHARGE, M_PROTON,  "tab:red"),
    "Alpha":    Particle("Alpha",     +2*ELEM_CHARGE, 2*M_PROTON + 2*M_NEUTRON, "tab:green"),
}

# ────────────────────────────────────────────────────────────────────────────────
# PHYSICS HELPERS
# ────────────────────────────────────────────────────────────────────────────────
def cyclotron_frequency(q: float, B: float, m: float) -> float:
    """Cyclotron frequency f = q B / (2π m)."""
    return abs(q) * B / (2 * PI * m)


def kinetic_from_turns(N: int, q: float, V_acc: float) -> float:
    """Non‑relativistic kinetic energy after N turns: K = N * q * V (J)."""
    return max(0.0, N) * abs(q) * max(0.0, V_acc)


def speed_from_K(K: float, m: float) -> float:
    """v from K = ½ m v² (non‑relativistic)."""
    v = math.sqrt(max(0.0, 2 * K / m))
    return float(v)


def radius_in_B(v: float, m: float, q: float, B: float) -> float:
    """Uniform circular motion radius r = m v / (|q| B)."""
    if B <= 0 or abs(q) == 0:
        return float("inf")
    return m * v / (abs(q) * B)


def nonrelativistic_ok(v: float) -> bool:
    """Warn if v exceeds ~10% of c."""
    return v <= 0.1 * C

# ────────────────────────────────────────────────────────────────────────────────
# UI LAYOUT
# ────────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Virtual Cyclotron (Year 7)",
    page_icon="🧲",
    layout="wide",
)

st.title("🧲 Virtual Cyclotron – Explore the Atom!")
st.markdown(
    """
Welcome! Today we're going to be curious about the **atom** and a simple particle accelerator called a **cyclotron**. 
Think of it as a *merry‑go‑round for charged particles*, steered by magnets and given a push by electricity.

> “The universe is not only queerer than we suppose, it is queerer than we **can** suppose.” – **(playfully channeling Prof. Brian Cox vibes)**
"""
)

# Sidebar controls
st.sidebar.header("Controls")
mode = st.sidebar.radio("Explore:", ["Atom Explorer", "Isotope Builder", "Cyclotron Simulator", "Quick Quiz"], index=0)

# ────────────────────────────────────────────────────────────────────────────────
# TAB 1: ATOM EXPLORER
# ────────────────────────────────────────────────────────────────────────────────
if mode == "Atom Explorer":
    st.subheader("🔬 What’s inside the atom?")
    Z = st.slider("Number of protons (Z)", 1, 20, 6)
    N = st.slider("Number of neutrons (N)", 0, 26, 6)
    e_count = st.slider("Number of electrons", 0, 20, 6)

    A = Z + N
    charge = (Z - e_count) * ELEM_CHARGE

    col1, col2 = st.columns([1,1])
    with col1:
        st.markdown(f"**Element approximation:** Z = {Z}, A = {A}")
        st.markdown(f"**Net charge:** {(Z - e_count)} e")
        st.markdown("**Rule of thumb:** Neutral atoms have electrons = protons.")

    with col2:
        # Simple Bohr-like shells for display
        fig, ax = plt.subplots(figsize=(4,4))
        ax.set_aspect('equal')
        ax.axis('off')
        # nucleus
        nuc = plt.Circle((0,0), 0.2, color='gold', ec='k')
        ax.add_artist(nuc)
        ax.text(0,0, f"Z={Z}\nN={N}", ha='center', va='center', fontsize=10)
        # shells (max 4 shells visual)
        shell_capacities = [2, 8, 8, 18]
        remaining = e_count
        radii = [0.6, 1.0, 1.4, 1.8]
        for cap, r in zip(shell_capacities, radii):
            theta = np.linspace(0, 2*np.pi, 200)
            ax.plot(r*np.cos(theta), r*np.sin(theta), lw=1)
            n_on_shell = min(cap, remaining)
            if n_on_shell > 0:
                angles = np.linspace(0, 2*np.pi, n_on_shell, endpoint=False)
                for ang in angles:
                    ax.plot([0, r*np.cos(ang)], [0, r*np.sin(ang)], lw=0.5, alpha=0.3)
                    ax.scatter([r*np.cos(ang)], [r*np.sin(ang)], s=40)
                remaining -= n_on_shell
        st.pyplot(fig, use_container_width=False)

    st.info("Electrons like to arrange themselves in shells. The pattern here is simplified for Year 7.")

# ────────────────────────────────────────────────────────────────────────────────
# TAB 2: ISOTOPE BUILDER
# ────────────────────────────────────────────────────────────────────────────────
elif mode == "Isotope Builder":
    st.subheader("🧱 Build an Isotope")
    Z = st.number_input("Protons (Z)", 1, 92, 6)
    N = st.number_input("Neutrons (N)", 0, 150, 6)
    A = Z + N

    mass_u = Z * 1.007276 + N * 1.008665  # very rough atomic mass in u
    st.markdown(f"**Mass number (A):** {A}")
    st.markdown(f"**Approx. atomic mass:** {mass_u:.3f} u (rough)")
    stability_hint = "Often stable" if 1 <= Z <= 20 and abs(N - Z) <= 2 else "May be unstable"
    st.warning(f"Stability check (cartoon): {stability_hint}. Real nuclear stability is more complex!")

# ────────────────────────────────────────────────────────────────────────────────
# TAB 3: CYCLOTRON SIMULATOR
# ────────────────────────────────────────────────────────────────────────────────
elif mode == "Cyclotron Simulator":
    st.subheader("⚡ Spin up a Cyclotron")
    colA, colB = st.columns([1,1])

    with colA:
        particle_name = st.selectbox("Choose a particle", list(PARTICLE_PRESETS.keys()), index=1)
        particle = PARTICLE_PRESETS[particle_name]
        B = st.slider("Magnetic field B (tesla)", 0.1, 2.0, 1.0, 0.1)
        V_acc = st.slider("Accelerating voltage per gap (V)", 10.0, 5_000.0, 500.0, 10.0)
        turns = st.slider("Number of accelerating turns", 0, 500, 50, 1)

    with colB:
        f = cyclotron_frequency(particle.q, B, particle.m)
        K = kinetic_from_turns(turns, particle.q, V_acc)  # Joules
        v = speed_from_K(K, particle.m)
        r = radius_in_B(v, particle.m, particle.q, B)

        st.metric("Cyclotron frequency f", f"{f/1e6:.3f} MHz")
        st.metric("Kinetic energy K", f"{K/1.602e-19:.2f} eV")
        st.metric("Speed v", f"{v/C*100:.2f} % of c")
        st.metric("Orbit radius r", f"{r:.3e} m")

        if not nonrelativistic_ok(v):
            st.error("Relativity alert: speed > 10% of c. Our simple formulas start to break down.")

    # Path picture (top view)
    st.markdown("### Top‑down view of the orbit")
    fig, ax = plt.subplots(figsize=(5,5))
    ax.set_aspect('equal')
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.grid(True, alpha=0.3)

    # Draw several growing circles to show spiralling out as energy increases
    n_circles = max(1, turns // 10)
    radii = np.linspace(0.05*r if r>0 else 0.0, r, n_circles)
    theta = np.linspace(0, 2*np.pi, 400)
    for rr in radii:
        ax.plot(rr*np.cos(theta), rr*np.sin(theta), lw=1, color=particle.color)
    ax.scatter([0],[0], c='k', s=30, label='Centre')
    ax.legend(loc='upper right')
    st.pyplot(fig)

    st.info("In a *perfect* cyclotron, the frequency doesn’t depend on the radius: f = qB / (2πm). That’s why a single radio frequency can keep giving the particle a push each time it crosses the gap.")

    with st.expander("Show formulas"):
        st.latex(r"f = \frac{qB}{2\pi m}\quad\; K = N\,qV\quad\; r = \frac{mv}{|q|B}\quad\; K = \tfrac{1}{2}mv^2")

# ────────────────────────────────────────────────────────────────────────────────
# TAB 4: QUIZ
# ────────────────────────────────────────────────────────────────────────────────
elif mode == "Quick Quiz":
    st.subheader("📝 Quick Quiz")
    q1 = st.radio("1) Which particles live in the nucleus?", ["Electrons only", "Protons and neutrons", "Neutrons and electrons"], index=1)
    q2 = st.radio("2) In a cyclotron, what keeps a charged particle moving in a circle?", ["Electric field", "Magnetic field", "Gravity"], index=1)
    q3 = st.radio("3) If you double B, the cyclotron frequency…", ["doubles", "stays the same", "halves"], index=0)

    score = 0
    score += 1 if q1 == "Protons and neutrons" else 0
    score += 1 if q2 == "Magnetic field" else 0
    score += 1 if q3 == "doubles" else 0

    st.success(f"Score: {score}/3")

# ────────────────────────────────────────────────────────────────────────────────
# FOOTER / SAFETY
# ────────────────────────────────────────────────────────────────────────────────
st.divider()
st.caption("This is a simplified educational model for KS3/Year 7. Real cyclotrons need relativity, RF phase, vacuum systems and much more.")
