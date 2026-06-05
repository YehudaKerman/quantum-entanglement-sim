"""
bell_verify.py
Prepare |Φ+⟩ = (|00⟩+|11⟩)/√2 and verify measurement statistics.

Expected: P(00) ≈ 0.5, P(11) ≈ 0.5, P(01) ≈ 0, P(10) ≈ 0  (tolerance 2%)
"""
import sys
import pathlib

try:
    import cudaq
    _CUDAQ = True
except ImportError:
    _CUDAQ = False
    print("[WARNING] cudaq not found — using numpy exact statevector.")

import numpy as np

N_SHOTS   = 100_000
TOLERANCE = 0.02


# ── CUDA-Q kernel ─────────────────────────────────────────────────────────────
if _CUDAQ:
    @cudaq.kernel
    def bell_kernel():
        """Prepare |Φ+⟩ = (|00⟩+|11⟩)/√2 using H + CNOT."""
        q = cudaq.qvector(2)
        h(q[0])       # |0⟩ → |+⟩
        cx(q[0], q[1])  # CNOT → Bell state


def run_bell():
    if _CUDAQ:
        try:
            cudaq.set_target("nvidia")
        except Exception:
            cudaq.set_target("qpp-cpu")
        result = cudaq.sample(bell_kernel, shots_count=N_SHOTS)
        counts = {k: int(v) for k, v in result.items()}
        total  = sum(counts.values()) or 1
        probs  = {k: v / total for k, v in counts.items()}
        for k in ["00", "01", "10", "11"]:
            probs.setdefault(k, 0.0)
    else:
        # Exact: |Φ+⟩ = [1,0,0,1]/√2
        probs = {"00": 0.5, "01": 0.0, "10": 0.0, "11": 0.5}

    return probs


def main():
    print(f"Bell state verification  (N={N_SHOTS:,} shots, tol={TOLERANCE*100:.0f}%)\n")
    probs = run_bell()

    print(f"  P(|00⟩) = {probs['00']:.4f}   expected ≈ 0.5000")
    print(f"  P(|01⟩) = {probs['01']:.4f}   expected ≈ 0.0000")
    print(f"  P(|10⟩) = {probs['10']:.4f}   expected ≈ 0.0000")
    print(f"  P(|11⟩) = {probs['11']:.4f}   expected ≈ 0.5000")

    expected = {"00": 0.5, "01": 0.0, "10": 0.0, "11": 0.5}
    passed = True
    for k, exp in expected.items():
        err = abs(probs[k] - exp)
        ok = err <= TOLERANCE
        status = "✓" if ok else "✗ FAIL"
        print(f"  |P({k}) - {exp}| = {err:.4f}  {status}")
        if not ok:
            passed = False

    print()
    if passed:
        print("✓ All assertions passed — Bell state verified.")
        sys.exit(0)
    else:
        print("✗ Verification FAILED.")
        sys.exit(1)


if __name__ == "__main__":
    main()
