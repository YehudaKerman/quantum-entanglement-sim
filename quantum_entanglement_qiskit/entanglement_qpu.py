"""
entanglement_qpu.py
Step 3 — IBM QPU real hardware.

Hamiltonian: H = J*(sx⊗sx)
Circuit:     |00⟩ → Rxx(2*J*t) → measure entropy

All circuits are built upfront and submitted as a single job
to avoid multiple queue waits on IBM hardware.
"""

import math
import csv
import pathlib
import os
from dotenv import load_dotenv

from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

# ── Parameters ────────────────────────────────────────────────────────────────
J    = 1.0
dt   = 0.05
T    = math.pi / 2
SHOTS = 10000

IBM_INSTANCE = "crn:v1:bluemix:public:quantum-computing:us-east:a/d1038378a680470b9938c9a515770506:9fdc0b57-08a8-41e0-9ac6-2a94505fc93b::"

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# ── Load token & connect ──────────────────────────────────────────────────────
load_dotenv(pathlib.Path(__file__).parent.parent / ".env")
token = os.getenv("IBM_TOKEN")

service = QiskitRuntimeService(channel="ibm_cloud", token=token, instance=IBM_INSTANCE)
backend = service.least_busy(operational=True, simulator=False)
print(f"Using backend: {backend.name}")   # .name is a property, not a method

sampler = SamplerV2(backend)

# ── Build all circuits upfront ────────────────────────────────────────────────
circuits = []
times = []
t = 0.0
while t <= T + 1e-9:
    qc = QuantumCircuit(2)
    qc.rxx(2 * J * t, 0, 1)
    qc.measure_all()
    circuits.append(transpile(qc, backend))
    times.append(round(t, 6))
    t = round(t + dt, 10)

print(f"Submitting {len(circuits)} circuits as a single job...")

# ── Submit single job ─────────────────────────────────────────────────────────
job = sampler.run(circuits, shots=SHOTS)
print(f"Job ID: {job.job_id()}")
print("Waiting for results...")
results = job.result()
print("Done.")

# ── Process results ───────────────────────────────────────────────────────────
def xlx(x):
    return x * math.log(x) if x > 1e-15 else 0.0

rows = []
for i, t in enumerate(times):
    counts = results[i].data.meas.get_counts()
    total  = sum(counts.values())
    probs  = {k: v / total for k, v in counts.items()}
    for key in ["00", "01", "10", "11"]:
        probs.setdefault(key, 0.0)

    p0 = probs["00"] + probs["01"]
    p1 = probs["10"] + probs["11"]
    S  = -xlx(p0) - xlx(p1)

    rows.append({
        "t":   t,
        "S":   S,
        "P00": probs["00"],
        "P01": probs["01"],
        "P10": probs["10"],
        "P11": probs["11"],
    })

# ── Save results ──────────────────────────────────────────────────────────────
outpath = RESULTS_DIR / "entropy_qiskit_qpu.csv"
with open(outpath, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["t", "S", "P00", "P01", "P10", "P11"])
    writer.writeheader()
    writer.writerows(rows)

S_max = max(r["S"] for r in rows)
print(f"Steps:  {len(rows)}")
print(f"S_max:  {S_max:.6f}  (expected ln2 = {math.log(2):.6f})")
print(f"Saved:  {outpath}")
