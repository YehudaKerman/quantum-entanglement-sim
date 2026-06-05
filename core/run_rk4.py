"""
run_rk4.py
Wrapper: compiles matrix_physics.cpp and runs it with given parameters.
Saves output to results/entropy_rk4.csv (renamed from results.dat).

Usage:
    python core/run_rk4.py [--J 1.0] [--dt 0.05] [--T 1.5708] [--state 1]

State choices (same as entanglement.cpp):
    1=|00⟩  2=|11⟩  3=|++⟩  4=custom  5=Bell  6=|01⟩
"""
import argparse
import math
import pathlib
import subprocess
import shutil
import os

ROOT    = pathlib.Path(__file__).parent.parent
CORE    = ROOT / "core"
BUILD   = ROOT / "build"
RESULTS = ROOT / "results"

BUILD.mkdir(exist_ok=True)
RESULTS.mkdir(exist_ok=True)

BINARY = BUILD / "quantum_sim_rk4"


def compile_if_needed():
    src = CORE / "matrix_physics.cpp"
    if not BINARY.exists() or src.stat().st_mtime > BINARY.stat().st_mtime:
        print("Compiling matrix_physics.cpp ...")
        cmd = ["g++", "-std=c++17", "-O2", "-o", str(BINARY), str(src)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stderr)
            raise RuntimeError("Compilation failed")
        print("Compiled OK.")


def run(J: float, dt: float, T: float, state: int, pA: float = 0.5, pB: float = 0.5):
    compile_if_needed()

    # Write input file: omegaA omegaB J dt Tmax Tmeasure stateChoice
    # ωA=ωB=0 → pure coupling Hamiltonian H = J*(σx⊗σx), matches CUDA-Q Rxx gate
    Tmeasure = T + 1.0   # no measurement during simulation
    inp = f"0.0 0.0 {J} {dt} {T} {Tmeasure} {state}"
    if state == 4:
        inp += f" {pA} {pB}"

    input_file = BUILD / "input_cudaq_comparison.dat"
    input_file.write_text(inp)

    # Run from BUILD dir (writes results.dat there)
    result = subprocess.run(
        [str(BINARY), str(input_file)],
        capture_output=True, text=True, cwd=str(BUILD)
    )
    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("Simulation failed")

    # Convert results.dat → results/entropy_rk4.csv
    dat = BUILD / "results.dat"
    if not dat.exists():
        raise FileNotFoundError("results.dat not produced")

    out = RESULTS / "entropy_rk4.csv"
    with open(dat) as fin, open(out, "w") as fout:
        fout.write("t,S,P00,P01,P10,P11\n")
        next(fin)   # skip header
        for line in fin:
            cols = line.split()
            if len(cols) < 4:
                continue
            t_, S_, probA, probB = cols[0], cols[1], cols[2], cols[3]
            # For ωA=ωB=0 and |00⟩ start: P01=P10=0, P11=1-P00
            # We use probA ≈ P(|0⟩_A) and probB ≈ P(|0⟩_B) to estimate probs
            P00 = float(probA) * float(probB)
            P11 = (1 - float(probA)) * (1 - float(probB))
            P01 = float(probA) * (1 - float(probB))
            P10 = (1 - float(probA)) * float(probB)
            fout.write(f"{t_},{S_},{P00:.8f},{P01:.8f},{P10:.8f},{P11:.8f}\n")

    print(f"Saved: {out}")
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--J",     type=float, default=1.0)
    parser.add_argument("--dt",    type=float, default=0.05)
    parser.add_argument("--T",     type=float, default=math.pi / 2)
    parser.add_argument("--state", type=int,   default=1)
    args = parser.parse_args()

    print(f"J={args.J}  dt={args.dt}  T={args.T:.4f}  state={args.state}")
    run(args.J, args.dt, args.T, args.state)


if __name__ == "__main__":
    main()
