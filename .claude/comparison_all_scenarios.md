# Analytical vs Numerical Comparison — All Scenarios
Generated: 2026-06-04  |  dt=0.05  |  RK4

## Formulas used

- **|00⟩, |11⟩**: λ₋ = (J/Ω₊)² sin²(Ω₊t) → S_max when sin²=1
- **Bell**: λ±(t) = ½[1 ± (2Jδ/Ω₊²) sin²(Ω₊t)], S(0)=ln2
- **|01⟩**: λ± = cos²(Ω₋t), sin²(Ω₋t) → S_max=ln2, two minima per period
- Ω₊ = √[(ωA+ωB)²/4 + J²],  Ω₋ = √[(ωA−ωB)²/4 + J²]

## Results table

| Scenario                               | State  | S(0)_A   | S(0)_N   | S_max_A  | S_max_N  | freq_A   | freq_N   | err_Smax   | err_freq   |
|----------------------------------------|--------|----------|----------|----------|----------|----------|----------|----------|----------|
| scenario1_no_coupling                  | |00⟩   | 0.000000 | -0.000000 | 0.000000 | -0.000000 | —        | —        | — | — |
| scenario2_resonance                    | |00⟩   | 0.000000 | -0.000000 | 0.500402 | 0.500395 | 2.236068 | 2.235125 | 0.0015% | 0.0422% |
| scenario3_measurement                  | |00⟩   | 0.000000 | -0.000000 | 0.500402 | 0.500394 | 2.236068 | 2.224136 | 0.0017% | 0.5336% |
| scenario4_detuning                     | |00⟩   | 0.000000 | -0.000000 | 0.028400 | 0.028399 | 6.013319 | 6.011552 | 0.0009% | 0.0294% |
| scenario5_measurement_opposite         | |01⟩   | 0.000000 | -0.000000 | 0.693147 | 0.693139 | 2.000000 | 2.010619 | 0.0012% | 0.5310% |
| case1_00                               | |00⟩   | 0.000000 | -0.000000 | 0.500402 | 0.500394 | 2.236068 | 2.234021 | 0.0017% | 0.0915% |
| case2_11                               | |11⟩   | 0.000000 | -0.000000 | 0.500402 | 0.500394 | 2.236068 | 2.234021 | 0.0017% | 0.0915% |
| case3_plusplus                         | |++⟩   | —        | -0.000000 | —        | 0.679515 | —        | 1.055998 | — | — |
| case4_custom_08_02                     | custom | —        | -0.000000 | —        | 0.560148 | —        | 1.984164 | — | — |
| case5_bell                             | Bell   | 0.693147 | 0.693147 | 0.693147 | 0.693147 | 2.236068 | 2.234021 | 0.0000% | 0.0915% |

## Detailed errors

### scenario1_no_coupling  [|00⟩]  ωA=1.0 ωB=2.0 J=0.0
- S(0): analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- S_max: analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- freq: analytic=`—` numeric=`—` |err|=—

### scenario2_resonance  [|00⟩]  ωA=1.0 ωB=1.0 J=0.5
- S(0): analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- S_max: analytic=`0.50040242` numeric=`0.50039500` |err|=7.424e-06  (0.00148%)
- freq: analytic=`2.23606798` numeric=`2.23512521` |err|=9.428e-04  (0.04216%)

### scenario3_measurement  [|00⟩]  ωA=1.0 ωB=1.0 J=0.5  T_meas=10
- S(0): analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- S_max: analytic=`0.50040242` numeric=`0.50039400` |err|=8.424e-06  (0.00168%)
- freq: analytic=`2.23606798` numeric=`2.22413639` |err|=1.193e-02  (0.53360%)

### scenario4_detuning  [|00⟩]  ωA=1.0 ωB=5.0 J=0.2
- S(0): analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- S_max: analytic=`0.02839964` numeric=`0.02839940` |err|=2.431e-07  (0.00086%)
- freq: analytic=`6.01331855` numeric=`6.01155221` |err|=1.766e-03  (0.02937%)

### scenario5_measurement_opposite  [|01⟩]  ωA=1.0 ωB=1.0 J=0.5  T_meas=10
- S(0): analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- S_max: analytic=`0.69314718` numeric=`0.69313900` |err|=8.181e-06  (0.00118%)
- freq: analytic=`2.00000000` numeric=`2.01061930` |err|=1.062e-02  (0.53096%)

### case1_00  [|00⟩]  ωA=1.0 ωB=1.0 J=0.5  T_meas=15
- S(0): analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- S_max: analytic=`0.50040242` numeric=`0.50039400` |err|=8.424e-06  (0.00168%)
- freq: analytic=`2.23606798` numeric=`2.23402144` |err|=2.047e-03  (0.09152%)

### case2_11  [|11⟩]  ωA=1.0 ωB=1.0 J=0.5  T_meas=15
- S(0): analytic=`0.00000000` numeric=`-0.00000000` |err|=0 (exact)
- S_max: analytic=`0.50040242` numeric=`0.50039400` |err|=8.424e-06  (0.00168%)
- freq: analytic=`2.23606798` numeric=`2.23402144` |err|=2.047e-03  (0.09152%)

### case3_plusplus  [|++⟩]  ωA=1.0 ωB=1.0 J=0.5  T_meas=15
- S(0): analytic=`—` numeric=`-0.00000000` |err|=—
- S_max: analytic=`—` numeric=`0.67951500` |err|=—
- freq: analytic=`—` numeric=`1.05599753` |err|=—

### case4_custom_08_02  [custom]  ωA=1.0 ωB=1.0 J=0.5  T_meas=15
- S(0): analytic=`—` numeric=`-0.00000000` |err|=—
- S_max: analytic=`—` numeric=`0.56014800` |err|=—
- freq: analytic=`—` numeric=`1.98416378` |err|=—

### case5_bell  [Bell]  ωA=1.0 ωB=1.0 J=0.5  T_meas=15
- S(0): analytic=`0.69314718` numeric=`0.69314700` |err|=1.806e-07  (0.00003%)
- S_max: analytic=`0.69314718` numeric=`0.69314700` |err|=1.806e-07  (0.00003%)
- S_min: analytic=`0.32508297` numeric=`0.32511000` |err|=2.703e-05  (0.00831%)
- freq: analytic=`2.23606798` numeric=`2.23402144` |err|=2.047e-03  (0.09152%)
