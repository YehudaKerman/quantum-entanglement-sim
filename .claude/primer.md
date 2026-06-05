---
project: entaglement
updated: 2026-06-02
---
## Active State
**Doing:** הכנה לישיבה עם המרצה
**Done:** סימולציה מלאה + 30 סרטוני בלוך (10 תרחישים × 3 סגנונות) + גרפים MATLAB
**Next:** השלמת סעיפי Results ב-report.tex
**Blockers:** none

## קבצים מרכזיים
- `entanglement.cpp` — קוד C++ מלא (compile: `g++ -std=c++17 entanglement.cpp -o entanglement`)
- `plot_results.m` — גרפים לכל התיקיות (מייצר plot.png + entropy_comparison.png)
- `bloch_animation.m` — 3 סגנונות סרטון לכל תרחיש (style1/2/3_*.mp4), FPS=20
- `report.tex` — שלד LaTeX מלא

## מבנה results/
```
results/
  scenario1_no_coupling/     omegaA=1, omegaB=2, J=0
  scenario2_resonance/       omegaA=1, omegaB=1, J=0.5
  scenario3_measurement/     same + Tmeasure=10
  scenario4_detuning/        omegaA=1, omegaB=5, J=0.2
  scenario5_measurement_opposite/ |01⟩ + Tmeasure=10
  case1_00 / case2_11 / case3_plusplus / case4_custom_08_02 / case5_bell
```
כל תיקייה: results.dat + plot.png + style1/2/3_*.mp4

## פרמטרים משותפים ל-cases
omegaA=omegaB=1, J=0.5, dt=0.05, Tmax=30, Tmeasure=15
