%============================================================
% compare_qiskit_methods.m
% Compares Von Neumann entropy across all Qiskit simulation methods:
%   1. Statevector (exact, no noise)
%   2. Noise simulator (FakeTorino)
%   3. IBM QPU (real hardware)
%
% All use H = J*(sx⊗sx), J=1, |00⟩ initial state
%============================================================

base = 'results';

%-- Load data -----------------------------------------------
sv  = readmatrix(fullfile(base, 'entropy_qiskit_statevector.csv'), 'NumHeaderLines', 1);
ns  = readmatrix(fullfile(base, 'entropy_qiskit_noise_sim.csv'),   'NumHeaderLines', 1);
qpu = readmatrix(fullfile(base, 'entropy_qiskit_qpu.csv'),         'NumHeaderLines', 1);
tr      = readmatrix(fullfile(base, 'entropy_qiskit_trotter.csv'),  'NumHeaderLines', 1);
tr_qpu  = readmatrix(fullfile(base, 'entropy_trotter_qpu.csv'),     'NumHeaderLines', 1);
cudaq_f = readmatrix(fullfile(base, 'entropy_cudaq_full_H.csv'),    'NumHeaderLines', 1);
cpp = readmatrix(fullfile(base, 'scenario2_resonance', 'results.dat'), 'NumHeaderLines', 1);

% Qiskit columns: t, S, P00, P01, P10, P11
t_sv  = sv(:,1);  S_sv  = sv(:,2);
t_ns  = ns(:,1);  S_ns  = ns(:,2);
t_qpu = qpu(:,1); S_qpu = qpu(:,2);
t_tr     = tr(:,1);      S_tr     = tr(:,2);
t_tr_qpu = tr_qpu(:,1);  S_tr_qpu = tr_qpu(:,2);
t_cudaq_f = cudaq_f(:,1); S_cudaq_f = cudaq_f(:,2);

% C++ columns: Time, Entropy, Prob_A_0, Prob_B_0, rx, ry, rz (x2)
t_cpp = cpp(:,1); S_cpp = cpp(:,2);

%-- Analytical references -----------------------------------
% H = J*XX only (J=1): for Statevector / Noise Sim / QPU
t_ref1 = linspace(0, pi/2, 500);
S_ref1 = -cos(t_ref1).^2 .* log(cos(t_ref1).^2 + 1e-15) ...
         -sin(t_ref1).^2 .* log(sin(t_ref1).^2 + 1e-15);

% Full H (omegaA=omegaB=1, J=0.5): for C++ / Trotter
% S_max = (J/Omega+)^2 * binary_entropy, Omega+ = sqrt(1 + J^2)
J_cpp = 0.5; OmegaP = sqrt(1^2 + J_cpp^2);
t_ref2 = linspace(0, 15, 500);
lam    = (J_cpp/OmegaP)^2 * sin(OmegaP * t_ref2).^2;
lam    = min(max(lam, 1e-15), 1-1e-15);
S_ref2 = -lam.*log(lam) - (1-lam).*log(1-lam);

%============================================================
% Figure 1a — H = J*XX only  (Statevector / Noise Sim / QPU)
%============================================================
figure('Name','H=J*XX: Qiskit Methods','Position',[100 100 900 480]);
hold on;

plot(t_ref1, S_ref1, 'k--', 'LineWidth', 1.2, 'DisplayName', 'Analytical');
plot(t_sv,   S_sv,   'b-',  'LineWidth', 2.0, 'DisplayName', 'Qiskit Statevector (exact)');
plot(t_ns,   S_ns,   'g-',  'LineWidth', 1.5, 'DisplayName', 'Noise Sim (FakeTorino)');
plot(t_qpu,  S_qpu,  'r-o', 'LineWidth', 1.5, 'MarkerSize', 4, 'DisplayName', 'IBM QPU (real hardware)');

yline(log(2), ':k', 'LineWidth', 1.0, 'Label', 'ln(2)');
xlabel('Time  [J^{-1}]', 'FontSize', 12);
ylabel('Von Neumann Entropy  S', 'FontSize', 12);
title('H = J(\sigma_x \otimes \sigma_x),  J=1,  |00\rangle', 'Interpreter','tex','FontSize',13);
legend('Location','northwest', 'FontSize', 10);
grid on; ylim([0, log(2)*1.15]);
saveas(gcf, fullfile(base, 'compare_H_simple.png'));

%============================================================
% Figure 1b — Full H  (C++ RK4 vs Qiskit Trotter)
%============================================================
figure('Name','Full H: C++ vs Trotter','Position',[120 120 900 480]);
hold on;

plot(t_ref2,    S_ref2,    'k--', 'LineWidth', 1.2, 'DisplayName', 'Analytical');
plot(t_cpp,     S_cpp,     'b-',  'LineWidth', 2.0, 'DisplayName', 'C++ RK4 (exact H)');
plot(t_cudaq_f, S_cudaq_f, 'm-',  'LineWidth', 1.5, 'DisplayName', 'CUDA-Q Trotter');
plot(t_tr_qpu,  S_tr_qpu,  'r-o', 'LineWidth', 1.5, 'MarkerSize', 4, 'DisplayName', 'Qiskit Trotter (IBM QPU)');

yline(log(2), ':k', 'LineWidth', 1.0, 'Label', 'ln(2)');
xlabel('Time', 'FontSize', 12);
ylabel('Von Neumann Entropy  S', 'FontSize', 12);
title('Full H: \omega_A=\omega_B=1,  J=0.5,  |00\rangle', 'Interpreter','tex','FontSize',13);
legend('Location','northwest', 'FontSize', 10);
grid on; ylim([0, log(2)*1.15]);
xlim([0, pi/sqrt(1 + 0.5^2)]);   % half period ≈ 2.81

%============================================================
% Figure 2 — Residuals from analytical
%============================================================
figure('Name','Residuals from Analytical','Position',[150 150 900 400]);
hold on;

% Interpolate analytical onto simulation time grids
S_ref_sv  = -cos(t_sv).^2  .* log(cos(t_sv).^2  + 1e-15) - sin(t_sv).^2  .* log(sin(t_sv).^2  + 1e-15);
S_ref_ns  = -cos(t_ns).^2  .* log(cos(t_ns).^2  + 1e-15) - sin(t_ns).^2  .* log(sin(t_ns).^2  + 1e-15);
S_ref_qpu = -cos(t_qpu).^2 .* log(cos(t_qpu).^2 + 1e-15) - sin(t_qpu).^2 .* log(sin(t_qpu).^2 + 1e-15);

plot(t_sv,  S_sv  - S_ref_sv,  'b-',  'LineWidth', 1.5, 'DisplayName', 'Statevector');
plot(t_ns,  S_ns  - S_ref_ns,  'g-',  'LineWidth', 1.5, 'DisplayName', 'Noise Sim');
plot(t_qpu, S_qpu - S_ref_qpu, 'r-o', 'LineWidth', 1.5, 'MarkerSize', 4, 'DisplayName', 'IBM QPU');

yline(0, '--k', 'LineWidth', 0.8);
xlabel('Time  [J^{-1}]', 'FontSize', 12);
ylabel('S_{sim} - S_{analytical}', 'FontSize', 12);
title('Residuals from Analytical Solution', 'FontSize', 13);
legend('Location','best', 'FontSize', 10);
grid on;

saveas(gcf, fullfile(base, 'compare_H_full.png'));

%============================================================
% Summary table
%============================================================
fprintf('\n=== H = J*XX (J=1) ===\n');
fprintf('%-25s  S_max      err vs ln2\n', 'Method');
fprintf('%-25s  %-9s  %s\n', repmat('-',1,25), '---------', '----------');
ln2 = log(2);
methods1 = {'Analytical', 'Statevector', 'Noise Sim', 'IBM QPU'};
Smax1    = [ln2, max(S_sv), max(S_ns), max(S_qpu)];
for k = 1:4
    err = abs(Smax1(k) - ln2) / ln2 * 100;
    fprintf('%-25s  %.6f   %.4f%%\n', methods1{k}, Smax1(k), err);
end

S_max_analytic_full = max(S_ref2);
fprintf('\n=== Full H (omegaA=omegaB=1, J=0.5) ===\n');
fprintf('%-25s  S_max      err vs analytic\n', 'Method');
fprintf('%-25s  %-9s  %s\n', repmat('-',1,25), '---------', '----------');
methods2 = {'Analytical', 'C++ RK4', 'CUDA-Q Trotter', 'Qiskit Trotter (QPU)'};
Smax2    = [S_max_analytic_full, max(S_cpp), max(S_cudaq_f), max(S_tr_qpu)];
for k = 1:4
    err = abs(Smax2(k) - S_max_analytic_full) / S_max_analytic_full * 100;
    fprintf('%-25s  %.6f   %.4f%%\n', methods2{k}, Smax2(k), err);
end

disp('Plots saved to results/');
