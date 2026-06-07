"""
entanglement_trotter_qpu.py
Trotterized full Hamiltonian on IBM QPU (or noise simulator).

H = 0.5*omegaA*(sz⊗I) + 0.5*omegaB*(I⊗sz) + J*(sx⊗sx)

Trotter step:
    RZ(omegaA*dt, q0) · RZ(omegaB*dt, q1) · Rxx(2*J*dt, q0, q1)

Parameters match C++ scenario2_resonance:
    omegaA=1, omegaB=1, J=0.5, dt=0.05, T=2.85 (just past half period)

Strategy: build all circuits upfront, submit as single job.
"""

import math
import csv
import pathlib
import os
from dotenv import load_dotenv

from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

# ── Parameters ────────────────────────────────────────────────────────────────
omega_A = 1.0
omega_B = 1.0
J       = 0.5
dt      = 0.05
T       = 2.85
SHOTS   = 10000

IBM_INSTANCE = "crn:v1:bluemix:public:quantum-computing:us-east:a/d1038378a680470b9938c9a515770506:9fdc0b57-08a8-41e0-9ac6-2a94505fc93b::"

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# ── Connect to IBM ────────────────────────────────────────────────────────────
load_dotenv(pathlib.Path(__file__).parent.parent / ".env")
token = os.getenv("IBM_TOKEN")

service = QiskitRuntimeService(channel="ibm_cloud", token=token, instance=IBM_INSTANCE)
backend = service.least_busy(operational=True, simulator=False)
print(f"Using backend: {backend.name}")

sampler = SamplerV2(backend)

# ── Build all circuits upfront ────────────────────────────────────────────────
# Circuit for time t = n*dt requires n Trotter blocks.
# Each block: RZ(omegaA*dt) · RZ(omegaB*dt) · Rxx(2*J*dt)

circuits = []
times    = []
t = dt   # t=0 is trivially S=0, skip it

while t <= T + 1e-9:
    n_steps = round(t / dt)

    qc = QuantumCircuit(2)
    for _ in range(n_steps):
        qc.rz(omega_A * dt, 0)
        qc.rz(omega_B * dt, 1)
        qc.rxx(2 * J * dt, 0, 1)
    qc.measure_all()

    circuits.append(transpile(qc, backend))
    times.append(round(t, 6))
    t = round(t + dt, 10)

print(f"Circuits: {len(circuits)}  (max depth: {circuits[-1].depth()} gates)")
print(f"Submitting single job...")

# ── Submit ────────────────────────────────────────────────────────────────────
job = sampler.run(circuits, shots=SHOTS)
print(f"Job ID: {job.job_id()}")
print("Waiting for results...")
results = job.result()
print("Done.")

# ── Process results ───────────────────────────────────────────────────────────
def xlx(x):
    return x * math.log(x) if x > 1e-15 else 0.0

rows = [{"t": 0.0, "S": 0.0}]   # t=0: S=0 exactly

for i, t in enumerate(times):
    counts = results[i].data.meas.get_counts()
    total  = sum(counts.values())
    probs  = {k: v / total for k, v in counts.items()}
    for key in ["00", "01", "10", "11"]:
        probs.setdefault(key, 0.0)

    p0 = probs["00"] + probs["01"]
    p1 = probs["10"] + probs["11"]
    S  = -xlx(p0) - xlx(p1)

    rows.append({"t": t, "S": S})

# ── Save ──────────────────────────────────────────────────────────────────────
outpath = RESULTS_DIR / "entropy_trotter_qpu.csv"
with open(outpath, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["t", "S"])
    writer.writeheader()
    writer.writerows(rows)

S_max = max(r["S"] for r in rows)
print(f"Steps:  {len(rows)}")
print(f"S_max:  {S_max:.6f}  (expected ~0.5004)")
print(f"Saved:  {outpath}")
