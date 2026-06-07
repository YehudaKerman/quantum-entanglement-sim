"""
entanglement_statevector.py
Step 1 — Qiskit local statevector simulation.

Hamiltonian: H = J*(sx⊗sx)
Circuit:     |00⟩ → Rxx(2*J*t) → measure entropy

Rxx(theta) = exp(-i * theta/2 * XX)
With theta = 2*J*t  →  exp(-i*J*t*XX)  ← exact time evolution for H = J*XX

This is identical in physics to the CUDA-Q version.
"""

import math
import csv
import pathlib
import numpy as np

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace, entropy

# ── Parameters ────────────────────────────────────────────────────────────────
J  = 1.0          # coupling strength
dt = 0.05         # time step
T  = math.pi / 2  # max time  (at t=pi/2J, S reaches ln2 for H=J*XX)

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# ── Simulation ────────────────────────────────────────────────────────────────
rows = []
t = 0.0
while t <= T + 1e-9:
    theta = 2 * J * t   # Rxx rotation angle

    # Build circuit: 2 qubits, start in |00⟩ (default)
    qc = QuantumCircuit(2)
    qc.rxx(theta, 0, 1)   # Rxx(theta) on qubits 0 and 1

    # Get exact statevector — no shots, no noise
    sv = Statevector(qc)   # shape: (4,) complex array for 2 qubits

    # Density matrix of qubit A by tracing out qubit B
    # partial_trace(state, qargs) traces OUT the listed qubits
    # qubit ordering in Qiskit: qubit 0 = rightmost in tensor product
    rho_A = partial_trace(sv, [1])   # trace out qubit 1 → keep qubit 0

    # Von Neumann entropy: S = -Tr(rho * log(rho))
    S = entropy(rho_A, base=math.e)  # natural log, same as C++ and CUDA-Q

    # Probabilities from statevector
    probs = sv.probabilities_dict()  # {'00': p, '01': p, '10': p, '11': p}

    rows.append({
        "t":   round(t, 6),
        "S":   S,
        "P00": probs.get("00", 0.0),
        "P01": probs.get("01", 0.0),
        "P10": probs.get("10", 0.0),
        "P11": probs.get("11", 0.0),
    })

    t = round(t + dt, 10)

# ── Save results ──────────────────────────────────────────────────────────────
outpath = RESULTS_DIR / "entropy_qiskit_statevector.csv"
with open(outpath, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["t", "S", "P00", "P01", "P10", "P11"])
    writer.writeheader()
    writer.writerows(rows)

S_max = max(r["S"] for r in rows)
print(f"Steps:  {len(rows)}")
print(f"S_max:  {S_max:.6f}  (expected ln2 = {math.log(2):.6f})")
print(f"Saved:  {outpath}")
