%============================================================
% plot_results.m
% Plots time evolution for all simulation scenarios.
%
% Reads results.dat from each scenario folder under results/
% Columns: Time Entropy Prob_A_0 Prob_B_0 rx_A ry_A rz_A rx_B ry_B rz_B
%
% Produces:
%   - One figure per scenario (populations A+B + entropy)
%   - One combined entropy comparison figure
%============================================================

scenarios = {
    'scenario1_no_coupling',        'No Coupling (J=0, \omega_A=1, \omega_B=2)';
    'scenario2_resonance',          'Resonance (\omega_A=\omega_B=1, J=0.5)';
    'scenario3_measurement',        'Measurement at T=10 (|00\rangle start)';
    'scenario4_detuning',           'Off-Resonance (\omega_A=1, \omega_B=5, J=0.2)';
    'scenario5_measurement_opposite','Measurement at T=10 (|01\rangle — opposite poles)';
    'case1_00',                     'Initial State |00\rangle';
    'case2_11',                     'Initial State |11\rangle';
    'case3_plusplus',               'Initial State |++\rangle';
    'case4_custom_08_02',           'Custom (p_A=0.8, p_B=0.2)';
    'case5_bell',                   'Bell State';
};

base_path = 'results';
colors    = lines(size(scenarios,1));

%------------------------------------------------------------
% Figure per scenario
%------------------------------------------------------------
for k = 1:size(scenarios,1)
    fpath = fullfile(base_path, scenarios{k,1}, 'results.dat');
    if ~isfile(fpath); continue; end

    data   = readmatrix(fpath);
    t      = data(:,1);
    S      = data(:,2);
    prob_A = data(:,3);
    prob_B = data(:,4);

    % Detect measurement (largest drop in entropy)
    dS = diff(S);
    [min_dS, idx] = min(dS);
    has_measure = (min_dS < -0.05);
    if has_measure; Tmeasure = t(idx); end

    figure('Name', scenarios{k,2}, 'Position', [100 100 800 550]);

    % --- Top: A and B populations on same axes ---
    subplot(2,1,1);
    plot(t, prob_A, 'b-',  'LineWidth', 1.5, 'DisplayName', 'P(|0\rangle_A)'); hold on;
    plot(t, prob_B, 'r--', 'LineWidth', 1.5, 'DisplayName', 'P(|0\rangle_B)');
    if has_measure
        xline(Tmeasure, '--k', 'LineWidth', 1.2, 'Label', 'T_{meas}');
    end
    ylim([-0.05 1.1]);
    ylabel('P(|0\rangle)');
    title(scenarios{k,2}, 'Interpreter', 'tex');
    legend('Location','best');
    grid on;

    % --- Bottom: Von Neumann entropy ---
    subplot(2,1,2);
    plot(t, S, 'm-', 'LineWidth', 1.5); hold on;
    if has_measure
        xline(Tmeasure, '--k', 'LineWidth', 1.2, 'Label', 'T_{meas}');
    end
    yline(log(2), ':k', 'LineWidth', 1, 'Label', 'ln(2)');
    ylim([0 log(2)*1.15]);
    xlabel('Time');
    ylabel('S (Von Neumann)');
    title('Entanglement Entropy');
    grid on;

    saveas(gcf, fullfile(base_path, scenarios{k,1}, 'plot.png'));
end

%------------------------------------------------------------
% Combined entropy comparison
%------------------------------------------------------------
figure('Name', 'Entropy Comparison', 'Position', [200 200 900 500]);
hold on;

for k = 1:size(scenarios,1)
    fpath = fullfile(base_path, scenarios{k,1}, 'results.dat');
    if ~isfile(fpath); continue; end
    data = readmatrix(fpath);
    plot(data(:,1), data(:,2), 'LineWidth', 1.5, 'Color', colors(k,:), ...
         'DisplayName', scenarios{k,2});
end

yline(log(2), ':k', 'LineWidth', 1.2, 'Label', 'S_{max}=ln(2)');
xlabel('Time');
ylabel('Von Neumann Entropy S');
title('Entanglement Entropy — All Scenarios');
legend('Location','best', 'Interpreter','tex');
grid on;
saveas(gcf, fullfile(base_path, 'entropy_comparison.png'));

disp('All plots saved.');
