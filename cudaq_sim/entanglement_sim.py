"""
entanglement_sim.py
Two-qubit entanglement via CUDA-Q circuit simulation.

Hamiltonian: H = J*(σx⊗σx)
Circuit approximation: Rxx(2*J*t) gate at each time step.

Rxx(θ) = exp(-i θ/2 * XX) — exact for H = J*XX with θ = 2*J*t.

Usage:
    python entanglement_sim.py [--J 1.0] [--dt 0.05] [--T 1.5708] [--shots 10000]
"""
import argparse
import csv
import math
import pathlib
import sys

# ── CUDA-Q import with fallback ──────────────────────────────────────────────
try:
    import cudaq
    _CUDAQ_AVAILABLE = True
except ImportError:
    _CUDAQ_AVAILABLE = False
    print("[WARNING] cudaq not found — running statevector simulation via numpy fallback.")

import numpy as np

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


# ── CUDA-Q kernel ─────────────────────────────────────────────────────────────
if _CUDAQ_AVAILABLE:
    @cudaq.kernel
    def entanglement_kernel(theta: float):
        """Two-qubit circuit: |00⟩ → exp_pauli(theta/2, XX) → measure.
        theta = 2*J*t  →  exp_pauli implements exp(-i*(theta/2)*XX)
        Exact unitary for H = J*(σx⊗σx) evolved for time t.
        """
        q = cudaq.qvector(2)
        exp_pauli(theta / 2, q, "XX")


# ── Numpy fallback: exact statevector ─────────────────────────────────────────
def _exact_statevector(theta: float) -> np.ndarray:
    """Exact action of Rxx(theta) on |00⟩.
    Rxx(θ)|00⟩ = cos(θ/2)|00⟩ - i sin(θ/2)|11⟩
    """
    c = math.cos(theta / 2)
    s = math.sin(theta / 2)
    # basis: |00⟩=0, |01⟩=1, |10⟩=2, |11⟩=3
    return np.array([c, 0, 0, -1j * s])


def _entropy_from_probs(probs: dict) -> float:
    """Von Neumann entropy from measurement probabilities.
    ρ_B eigenvalues ≈ P(0·) and P(1·).
    """
    p0 = probs.get("00", 0) + probs.get("01", 0)   # qubit A = 0
    p1 = probs.get("10", 0) + probs.get("11", 0)   # qubit A = 1
    def xlx(x): return x * math.log(x) if x > 1e-15 else 0.0
    return -xlx(p0) - xlx(p1)


# ── Main simulation ───────────────────────────────────────────────────────────
def run(J: float, dt: float, T: float, n_shots: int) -> list[dict]:
    """Simulate time evolution t ∈ [0, T] with step dt."""

    # Choose CUDA-Q target
    if _CUDAQ_AVAILABLE:
        try:
            cudaq.set_target("nvidia")
            print("CUDA-Q target: nvidia (GPU)")
        except Exception:
            cudaq.set_target("qpp-cpu")
            print("CUDA-Q target: qpp-cpu (CPU fallback)")

    rows = []
    t = 0.0
    while t <= T + 1e-9:
        theta = 2 * J * t   # rotation angle for Rxx

        if _CUDAQ_AVAILABLE:
            result = cudaq.sample(entanglement_kernel, theta, shots_count=n_shots)
            counts = {k: int(v) for k, v in result.items()}
            total = sum(counts.values()) or 1
            probs = {k: v / total for k, v in counts.items()}
            for key in ["00", "01", "10", "11"]:
                probs.setdefault(key, 0.0)
        else:
            # Exact statevector fallback
            psi = _exact_statevector(theta)
            probs = {
                "00": float(abs(psi[0])**2),
                "01": float(abs(psi[1])**2),
                "10": float(abs(psi[2])**2),
                "11": float(abs(psi[3])**2),
            }

        S = _entropy_from_probs(probs)
        rows.append({"t": t, "S": S,
                     "P00": probs["00"], "P01": probs["01"],
                     "P10": probs["10"], "P11": probs["11"]})
        t = round(t + dt, 10)

    return rows


def main():
    parser = argparse.ArgumentParser(description="CUDA-Q entanglement simulation")
    parser.add_argument("--J",     type=float, default=1.0)
    parser.add_argument("--dt",    type=float, default=0.05)
    parser.add_argument("--T",     type=float, default=math.pi / 2)
    parser.add_argument("--shots", type=int,   default=10000)
    args = parser.parse_args()

    print(f"J={args.J}  dt={args.dt}  T={args.T:.4f}  shots={args.shots}")
    data = run(args.J, args.dt, args.T, args.shots)

    outpath = RESULTS_DIR / "entropy_cudaq.csv"
    with open(outpath, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["t","S","P00","P01","P10","P11"])
        w.writeheader(); w.writerows(data)

    Smax = max(r["S"] for r in data)
    print(f"Steps: {len(data)}  S_max: {Smax:.6f}  (expected ln2 ≈ 0.693147)")
    print(f"Saved: {outpath}")


if __name__ == "__main__":
    main()
