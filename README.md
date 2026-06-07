# Two-Qubit Quantum Entanglement Simulation

Multi-method simulation of Von Neumann entanglement entropy in a two-qubit system.  
The same physics is implemented across four frameworks — C++, CUDA-Q, Qiskit (local), and IBM real quantum hardware — and compared against analytical solutions.

---

## Physics

### Hamiltonians

**Full Hamiltonian (C++ / CUDA-Q Trotter / Qiskit Trotter):**
```
H = 0.5·ωA·(σz⊗I) + 0.5·ωB·(I⊗σz) + J·(σx⊗σx)
```

**Simplified Hamiltonian (Qiskit Statevector / Noise Sim / IBM QPU direct):**
```
H = J·(σx⊗σx)
```

### Time Evolution
```
dρ/dt = -i[H, ρ]          (Liouville–von Neumann equation)
S = -Tr(ρ_A · ln ρ_A)     (Von Neumann entropy of subsystem A)
```

Initial state: |00⟩ — Parameters (resonance): ωA = ωB = 1, J = 0.5

---

## Methods

| Method | Framework | Hamiltonian | Execution |
|--------|-----------|-------------|-----------|
| **C++ RK4** | Custom C++ | Full H | Local CPU |
| **CUDA-Q Trotter** | NVIDIA CUDA-Q | Full H (Trotter) | GPU / numpy fallback |
| **Qiskit Statevector** | Qiskit + Aer | J·(σx⊗σx) | Local exact |
| **Qiskit Noise Sim** | Qiskit + FakeTorino | J·(σx⊗σx) | Local + noise model |
| **IBM QPU — direct** | Qiskit Runtime | J·(σx⊗σx) | IBM real hardware |
| **IBM QPU — Trotter** | Qiskit Runtime | Full H (Trotter) | IBM real hardware |

---

## Results

### H = J·(σx⊗σx) — Ideal vs Noise vs Real Hardware

![H simple comparison](results/compare_H_simple.png)

Three implementations of the simplified Hamiltonian, compared to the analytical solution `S(t) = H₂(sin²(Jt))` where H₂ is the binary entropy function.

**What the plot shows:**

- **Statevector (blue)** — exact statevector simulation. Overlaps the analytical curve to numerical precision (error < 0.007%).

- **Noise Sim / FakeTorino (green)** — simulates IBM hardware noise using calibration data from a real 127-qubit chip. The curve sits **systematically above** the analytical solution, especially near t=0 and t=π/2 where S≈0. This is caused by **readout error**: the noise model misclassifies |00⟩ as |01⟩ or |10⟩ with small probability, artificially inflating the marginal entropy.

- **IBM QPU (red)** — real quantum hardware. Follows the ideal curve closely at mid-range values of S, with visible **shot noise** near the boundaries. The noise signature here is different from FakeTorino: it's stochastic rather than systematic, because real readout errors vary shot-to-shot.

**S_max results:**

| Method | S_max | Error vs ln(2) |
|--------|-------|----------------|
| Analytical | 0.693147 | — |
| Statevector | 0.692721 | 0.061% |
| Noise Sim (FakeTorino) | 0.692715 | 0.062% |
| IBM QPU | 0.693082 | 0.009% |

The QPU result (0.009% error) is actually **more accurate** than the noise simulator — because the simplified circuit (single Rxx gate) has very little gate error, and the shot noise at S_max averages out well with 10,000 shots.

---

### Full H — C++ RK4 vs CUDA-Q vs IBM QPU (Trotter)

![Full H comparison](results/compare_H_full.png)

Three implementations of the full Hamiltonian over half a period (t ≈ 0 to 2.85), compared to the analytical formula:

```
λ(t) = (J/Ω₊)² · sin²(Ω₊t),   Ω₊ = √(1 + J²)
S(t) = -λ·ln(λ) - (1-λ)·ln(1-λ)
```

**What the plot shows:**

- **C++ RK4 (blue)** — 4th-order Runge-Kutta on the full 4×4 density matrix. Essentially exact: error < 0.002%. This is the reference solution.

- **CUDA-Q Trotter (magenta)** — first-order Trotterization of the Hamiltonian into three gates per step (RZ, RZ, Rxx), run on a numpy statevector. Trotter error accumulates as O(dt²) per step; with dt=0.05 the S_max error is 0.056%.

- **IBM QPU Trotter (red)** — same Trotterized circuit on real IBM hardware (max 13 gates per circuit). Hardware noise adds on top of Trotter error, yet S_max error remains below 0.1% — demonstrating that for short circuits, IBM hardware noise is manageable.

**Key physical insight:** S_max drops from ln(2) ≈ 0.693 (simplified H) to ≈ 0.500 (full H at resonance).  
The σz terms create local energy gaps that **compete** with the coupling J, reducing the maximum achievable entanglement. Analytically: S_max = H₂((J/Ω₊)²) where Ω₊ = √(1+J²).

**S_max results:**

| Method | S_max | Error vs analytical |
|--------|-------|---------------------|
| Analytical | ~0.5004 | — |
| C++ RK4 | 0.500394 | 0.002% |
| CUDA-Q Trotter | 0.500673 | 0.056% |
| Qiskit Trotter (IBM QPU) | 0.500541 | 0.029% |

---

## Project Structure

```
entaglement_project/
├── entanglement.cpp                          ← Full C++ simulation (RK4, density matrix)
├── Matrix.cpp                                ← Custom complex matrix class
├── plot_results.m                            ← MATLAB per-scenario visualization
├── bloch_animation.m                         ← Bloch sphere animations (30 videos)
├── compare_qiskit_methods.m                  ← All-methods comparison plots
│
├── quantum_entanglement_cudaq/
│   ├── entanglement_sim.py                   ← CUDA-Q: H = J·XX
│   ├── entanglement_sim_full_H.py            ← CUDA-Q: full H via Trotter
│   └── bell_verify.py                        ← Bell state verification
│
├── quantum_entanglement_qiskit/
│   ├── entanglement_statevector.py           ← Exact statevector (H = J·XX)
│   ├── entanglement_noise_sim.py             ← FakeTorino noise simulation
│   ├── entanglement_qpu.py                   ← IBM QPU (H = J·XX)
│   ├── entanglement_trotter.py               ← Trotterized full H (local)
│   └── entanglement_trotter_qpu.py           ← Trotterized full H (IBM QPU)
│
└── results/
    ├── entropy_qiskit_statevector.csv
    ├── entropy_qiskit_noise_sim.csv
    ├── entropy_qiskit_qpu.csv
    ├── entropy_qiskit_trotter.csv
    ├── entropy_trotter_qpu.csv
    ├── entropy_cudaq_full_H.csv
    ├── scenario*/results.dat                 ← C++ output (10 scenarios)
    └── *.png                                 ← Comparison plots
```

---

## Run

**C++ simulation:**
```bash
g++ -O2 -o entanglement entanglement.cpp
./entanglement input_case1.dat
```

**Qiskit (local):**
```bash
pip install qiskit qiskit-aer qiskit-ibm-runtime python-dotenv
python quantum_entanglement_qiskit/entanglement_statevector.py
python quantum_entanglement_qiskit/entanglement_trotter.py
```

**IBM QPU** (requires IBM Quantum account — add `IBM_TOKEN` to `.env`):
```bash
python quantum_entanglement_qiskit/entanglement_qpu.py
python quantum_entanglement_qiskit/entanglement_trotter_qpu.py
```

**CUDA-Q** (falls back to numpy if CUDA-Q not installed):
```bash
python quantum_entanglement_cudaq/entanglement_sim.py
python quantum_entanglement_cudaq/entanglement_sim_full_H.py
```

**MATLAB comparison plots:**
```matlab
compare_qiskit_methods   % all-methods comparison (runs from project root)
plot_results             % per-scenario C++ results
```

---

## References

- Nielsen & Chuang, *Quantum Computation and Quantum Information*, Ch. 2
- Preskill, *Lecture Notes on Quantum Information*, Ch. 2
- [Qiskit documentation](https://docs.quantum.ibm.com)
- [CUDA-Q documentation](https://nvidia.github.io/cuda-quantum)
