# Quantum Entanglement Dynamics — C++ Simulation

**Computational Physics 2 | Final Project**

Numerical simulation of two-qubit entanglement dynamics via the Liouville–von Neumann equation, implemented in C++ with 4th-order Runge–Kutta (RK4).

## Physics

**Hamiltonian:**
$$H = \frac{\omega_A}{2}(\sigma_z \otimes I) + \frac{\omega_B}{2}(I \otimes \sigma_z) + J(\sigma_x \otimes \sigma_x)$$

**Equation of motion:**
$$\frac{d\rho}{dt} = -i[H, \rho]$$

**Entanglement measure:** Von Neumann entropy $S = -\text{Tr}(\rho_B \ln \rho_B)$

## Structure

```
entanglement.cpp      ← Full simulation: Matrix<N> class + RK4 loop
plot_results.m        ← MATLAB: per-scenario plots (entropy + populations)
bloch_animation.m     ← MATLAB: 3-style Bloch sphere animations (MP4)
report.tex            ← LaTeX report (to be added)
results/              ← Output data and plots
  scenario1_no_coupling/
  scenario2_resonance/
  scenario3_measurement/
  scenario4_detuning/
  scenario5_measurement_opposite/
  case1_00/ case2_11/ case3_plusplus/ case4_custom_08_02/ case5_bell/
```

## Build & Run

```bash
g++ -std=c++17 -O2 entanglement.cpp -o entanglement

# Interactive
./entanglement

# From input file
./entanglement input.dat
```

**Input file format:**
```
omegaA  omegaB  J  dt  Tmax  Tmeasure  stateChoice
```

| stateChoice | Initial state |
|-------------|---------------|
| 1 | \|00⟩ |
| 2 | \|11⟩ |
| 3 | \|++⟩ |
| 4 | Custom (pA, pB) |
| 5 | Bell \|Φ+⟩ |
| 6 | \|01⟩ |

## Scenarios

| Scenario | Parameters | Physics |
|----------|-----------|---------|
| No coupling | J=0, ωA=1, ωB=2 | S=0 for all t |
| Resonance | ωA=ωB=1, J=0.5 | S oscillates, S_max≈0.500 |
| Measurement | Resonance + T_meas=10 | Entropy collapse at t=10 |
| Detuning | ωA=1, ωB=5, J=0.2 | S_max≈0.028 (small) |
| Opposite poles | \|01⟩ + T_meas=10 | S_max=ln2, collapse at t=10 |
| Bell state | \|Φ+⟩ | S(0)=ln2, never zero |

## Analytical vs Numerical

All numerical results agree with analytical predictions to < 0.1% error (dt=0.05, RK4).

| Quantity | Analytical | Numerical | Error |
|----------|-----------|-----------|-------|
| S(0) Bell | 0.69314718 | 0.69314700 | 1.8×10⁻⁷ |
| S_min Bell | 0.32508297 | 0.32511000 | 2.7×10⁻⁵ |
| Frequency (resonance) | 2.23607 | 2.23512 | 0.042% |

## MATLAB Visualizations

Each scenario produces:
- `plot.png` — entropy + populations vs time
- `style1_dual_sphere.mp4` — dual Bloch sphere with entanglement bridge
- `style2_distance_vector.mp4` — single sphere with A-B distance vector
- `style3_sphere_graph.mp4` — sphere + live entropy graph

## References

- Sakurai & Napolitano, *Modern Quantum Mechanics*, 3rd ed.
- Nielsen & Chuang, *Quantum Computation and Quantum Information*
- Press et al., *Numerical Recipes in C++*, 3rd ed.
