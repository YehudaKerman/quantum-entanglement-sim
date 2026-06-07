"""
entanglement_sim_full_H.py
CUDA-Q simulation of the full two-qubit Hamiltonian via Trotterization.

Full Hamiltonian:
    H = 0.5*omegaA*(sz⊗I) + 0.5*omegaB*(I⊗sz) + J*(sx⊗sx)

Trotter step (first-order):
    exp(-i*dt*H) ≈ RZ(omegaA*dt) ⊗ I
                 · I ⊗ RZ(omegaB*dt)
                 · Rxx(2*J*dt)

CUDA-Q uses exp_pauli for each term:
    exp_pauli(omegaA*dt/2, [q0], "Z")  →  exp(-i*omegaA*dt/2 * Z)
    exp_pauli(omegaB*dt/2, [q1], "Z")  →  exp(-i*omegaB*dt/2 * Z)
    exp_pauli(J*dt,        q,   "XX")  →  exp(-i*J*dt * XX)

Parameters match C++ scenario2_resonance:
    omegaA=1, omegaB=1, J=0.5, dt=0.05, T=15
"""

import argparse
import csv
import math
import pathlib

try:
    import cudaq
    _CUDAQ_AVAILABLE = True
except ImportError:
    _CUDAQ_AVAILABLE = False
    print("[WARNING] cudaq not found — running numpy Trotter fallback.")

import numpy as np

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


# ── CUDA-Q kernel ─────────────────────────────────────────────────────────────
if _CUDAQ_AVAILABLE:
    @cudaq.kernel
    def trotter_kernel(omega_A: float, omega_B: float, J: float,
                       dt: float, n_steps: int):
        """n_steps Trotter blocks on |00⟩."""
        q = cudaq.qvector(2)
        for _ in range(n_steps):
            exp_pauli(omega_A * dt / 2, [q[0]], "Z")
            exp_pauli(omega_B * dt / 2, [q[1]], "Z")
            exp_pauli(J * dt, q, "XX")


# ── Numpy fallback: exact Trotterized statevector ─────────────────────────────
def _rz(theta: float) -> np.ndarray:
    """RZ(theta) = exp(-i*theta/2*Z)  [2x2]"""
    return np.array([[np.exp(-0.5j * theta), 0],
                     [0,                     np.exp(0.5j * theta)]])


def _rxx(theta: float) -> np.ndarray:
    """Rxx(theta) = exp(-i*theta/2 * XX)  [4x4]"""
    c, s = math.cos(theta / 2), math.sin(theta / 2)
    return np.array([[c,    0,    0,  -1j*s],
                     [0,    c,  -1j*s,   0 ],
                     [0,  -1j*s,  c,     0 ],
                     [-1j*s, 0,   0,     c ]])


def _build_trotter_unitary(omega_A: float, omega_B: float,
                           J: float, dt: float) -> np.ndarray:
    """Single Trotter step as 4x4 unitary."""
    I2   = np.eye(2, dtype=complex)
    Rz0  = np.kron(_rz(omega_A * dt), I2)   # RZ on qubit 0
    Rz1  = np.kron(I2, _rz(omega_B * dt))   # RZ on qubit 1
    Rxx  = _rxx(2 * J * dt)
    return Rxx @ Rz1 @ Rz0                  # apply in order: Rz0, Rz1, Rxx


def _entropy_from_statevector(psi: np.ndarray) -> float:
    """Von Neumann entropy of qubit A by partial trace over qubit B."""
    rho = np.outer(psi, psi.conj())          # 4x4 density matrix
    rho_A = rho[:2, :2] + rho[2:, 2:]       # partial trace over qubit B
    eigs = np.linalg.eigvalsh(rho_A)
    eigs = eigs[eigs > 1e-15]
    return float(-np.sum(eigs * np.log(eigs)))


def _entropy_from_probs(probs: dict) -> float:
    """Entropy from measurement probabilities (used with CUDA-Q shots)."""
    p0 = probs.get("00", 0) + probs.get("01", 0)
    p1 = probs.get("10", 0) + probs.get("11", 0)
    def xlx(x): return x * math.log(x) if x > 1e-15 else 0.0
    return -xlx(p0) - xlx(p1)


# ── Main simulation ───────────────────────────────────────────────────────────
def run(omega_A: float, omega_B: float, J: float,
        dt: float, T: float, n_shots: int) -> list[dict]:

    if _CUDAQ_AVAILABLE:
        try:
            cudaq.set_target("nvidia")
            print("CUDA-Q target: nvidia (GPU)")
        except Exception:
            cudaq.set_target("qpp-cpu")
            print("CUDA-Q target: qpp-cpu (CPU fallback)")

    # Precompute single Trotter step matrix for numpy fallback
    U_step = _build_trotter_unitary(omega_A, omega_B, J, dt)

    psi = np.array([1, 0, 0, 0], dtype=complex)  # |00⟩
    rows = [{"t": 0.0, "S": 0.0}]                # S(0) = 0 exactly

    t = dt
    n = 1
    while t <= T + 1e-9:
        if _CUDAQ_AVAILABLE:
            result = cudaq.sample(trotter_kernel, omega_A, omega_B, J, dt, n,
                                  shots_count=n_shots)
            counts = {k: int(v) for k, v in result.items()}
            total  = sum(counts.values()) or 1
            probs  = {k: v / total for k, v in counts.items()}
            for key in ["00", "01", "10", "11"]:
                probs.setdefault(key, 0.0)
            S = _entropy_from_probs(probs)
        else:
            # Numpy: apply one more Trotter step to existing psi
            psi = U_step @ psi
            S   = _entropy_from_statevector(psi)

        rows.append({"t": round(t, 6), "S": S})
        t = round(t + dt, 10)
        n += 1

    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--omegaA", type=float, default=1.0)
    parser.add_argument("--omegaB", type=float, default=1.0)
    parser.add_argument("--J",      type=float, default=0.5)
    parser.add_argument("--dt",     type=float, default=0.05)
    parser.add_argument("--T",      type=float, default=15.0)
    parser.add_argument("--shots",  type=int,   default=10000)
    args = parser.parse_args()

    print(f"omegaA={args.omegaA}  omegaB={args.omegaB}  J={args.J}  "
          f"dt={args.dt}  T={args.T}")

    data = run(args.omegaA, args.omegaB, args.J, args.dt, args.T, args.shots)

    outpath = RESULTS_DIR / "entropy_cudaq_full_H.csv"
    with open(outpath, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["t", "S"])
        w.writeheader()
        w.writerows(data)

    S_max = max(r["S"] for r in data)
    print(f"Steps:  {len(data)}")
    print(f"S_max:  {S_max:.6f}  (expected ~0.5004)")
    print(f"Saved:  {outpath}")


if __name__ == "__main__":
    main()
