"""
entanglement_trotter.py
Qiskit Trotterized simulation of the full two-qubit Hamiltonian.

H = 0.5*omegaA*(sz⊗I) + 0.5*omegaB*(I⊗sz) + J*(sx⊗sx)

Trotter step (first-order):
    exp(-i*dt*H) ≈ exp(-i*dt*0.5*omegaA*sz⊗I)
                 · exp(-i*dt*0.5*omegaB*I⊗sz)
                 · exp(-i*dt*J*sx⊗sx)
               =  RZ(omegaA*dt, q0)
                · RZ(omegaB*dt, q1)
                · Rxx(2*J*dt, q0, q1)

Parameters match C++ scenario2_resonance:
    omegaA=1, omegaB=1, J=0.5, dt=0.05, T=15, state=|00>
"""

import math
import csv
import pathlib
import numpy as np

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace, entropy

# ── Parameters ────────────────────────────────────────────────────────────────
omega_A = 1.0
omega_B = 1.0
J       = 0.5
dt      = 0.05
T       = 15.0

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# ── Simulation ────────────────────────────────────────────────────────────────
# Build the circuit incrementally — one Trotter block per step.
# At each step we measure entropy from the current statevector.

qc = QuantumCircuit(2)   # starts in |00⟩

rows = []
t = 0.0

# Measure at t=0 before any evolution
sv    = Statevector(qc)
rho_A = partial_trace(sv, [1])
S     = entropy(rho_A, base=math.e)
rows.append({"t": 0.0, "S": float(S)})
t = round(dt, 10)

while t <= T + 1e-9:
    # One Trotter step: RZ(omegaA*dt) · RZ(omegaB*dt) · Rxx(2*J*dt)
    qc.rz(omega_A * dt, 0)
    qc.rz(omega_B * dt, 1)
    qc.rxx(2 * J * dt, 0, 1)

    sv    = Statevector(qc)
    rho_A = partial_trace(sv, [1])
    S     = entropy(rho_A, base=math.e)

    rows.append({"t": round(t, 6), "S": float(S)})
    t = round(t + dt, 10)

# ── Save results ──────────────────────────────────────────────────────────────
outpath = RESULTS_DIR / "entropy_qiskit_trotter.csv"
with open(outpath, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["t", "S"])
    writer.writeheader()
    writer.writerows(rows)

S_max = max(r["S"] for r in rows)
print(f"Steps:  {len(rows)}")
print(f"S_max:  {S_max:.6f}")
print(f"Saved:  {outpath}")
