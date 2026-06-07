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

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
from qiskit.quantum_info import partial_trace, entropy, Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino

# ── Parameters ────────────────────────────────────────────────────────────────
J  = 1.0          # coupling strength
dt = 0.05         # time step
T  = math.pi / 2  # max time  (at t=pi/2J, S reaches ln2 for H=J*XX)
SHOTS = 10000      # number of shots for noisy simulation (not used in statevector sim)


RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)
fake_backend = FakeTorino()
noise_model = NoiseModel.from_backend(fake_backend)
simulator = AerSimulator(method="density_matrix", noise_model=noise_model)
# ── Simulation ────────────────────────────────────────────────────────────────
rows = []
t = 0.0
while t <= T + 1e-9:
    theta = 2 * J * t   # Rxx rotation angle

    # Build circuit: 2 qubits, start in |00⟩ (default)
    qc = QuantumCircuit(2)
    qc.rxx(theta, 0, 1)   # Rxx(theta) on qubits 0 and 1
    qc.measure_all()
    qc_t = transpile(qc, simulator)
    job = simulator.run(qc_t, shots=SHOTS)
    counts = job.result().get_counts()
    total = sum(counts.values())
    probs = {k: v / total for k, v in counts.items()}
    for key in ["00", "01", "10", "11"]:
          probs.setdefault(key, 0.0)

    p0 = probs["00"] + probs["01"]  # qubit A = 0
    p1 = probs["10"] + probs["11"]  # qubit A = 1

    def xlx(x):
          return x * math.log(x) if x > 1e-15 else 0.0
    S = -xlx(p0) - xlx(p1)
    rows.append({
        "t":   round(t, 6),
          "S":   S,
          "P00": probs["00"],
          "P01": probs["01"],
          "P10": probs["10"],
          "P11": probs["11"],
    })

    t = round(t + dt, 10)

# ── Save results ──────────────────────────────────────────────────────────────
outpath = RESULTS_DIR / "entropy_qiskit_noise_sim.csv"
with open(outpath, "w", newline="") as f:
      writer = csv.DictWriter(f, fieldnames=["t", "S", "P00", "P01", "P10", "P11"])
      writer.writeheader()
      writer.writerows(rows)

S_max = max(r["S"] for r in rows)
print(f"Steps:  {len(rows)}")
print(f"S_max:  {S_max:.6f}  (expected ln2 = {math.log(2):.6f})")
print(f"Saved:  {outpath}")