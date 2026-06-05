# Two-Qubit Entanglement Simulation
### Hybrid C++ (RK4) + Python (CUDA-Q)

## Physics

**Hamiltonian:** `H = J·(σx⊗σx)`

Time evolution: `dρ/dt = -i[H, ρ]`  
Entropy: `S = -Tr(ρ_B ln ρ_B)`

## Architecture

```
core/matrix_physics.cpp   ← RK4 simulation (reuses original project)
  └─ core/run_rk4.py      ← Python wrapper: compiles & runs C++

cudaq_sim/entanglement_sim.py  ← CUDA-Q circuit: exp_pauli(Jt, XX)
cudaq_sim/bell_verify.py       ← Bell state verification

analysis/compare_plot.py  ← Comparison plot: RK4 vs CUDA-Q
results/                  ← entropy_rk4.csv, entropy_cudaq.csv, comparison.png
```

## Installation

```bash
pip install -r requirements.txt
# Eigen not needed — uses existing Matrix<N> class from entanglement.cpp
```

## Run

```bash
# 1. RK4 (C++)
python3 core/run_rk4.py --J 1.0 --dt 0.05 --T 1.5708 --state 1

# 2. CUDA-Q
python3 cudaq_sim/entanglement_sim.py --J 1.0 --dt 0.05 --T 1.5708 --shots 10000

# 3. Bell verification
python3 cudaq_sim/bell_verify.py

# 4. Plot
python3 analysis/compare_plot.py --J 1.0
```

## Expected output

- `S(t)` oscillates from 0 to ln(2) ≈ 0.693
- Maximum entanglement at `t = π/(4J)`
- RK4 and CUDA-Q curves overlap (within shot noise)
- Bell verification: P(00) ≈ P(11) ≈ 0.5, P(01) ≈ P(10) ≈ 0

## References

- Preskill, *Quantum Information*, Chapter 2
- Nielsen & Chuang, *Quantum Computation and Quantum Information*, Chapter 2
