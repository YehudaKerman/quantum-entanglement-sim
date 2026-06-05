%============================================================
% bloch_animation.m
% Three visualization styles for two-qubit entanglement dynamics.
%
% Style 1: Both spheres in same 3D space, connected by real 3D bridge
% Style 2: Single sphere + distance vector between A and B tips
% Style 3: Single sphere + live entropy graph below
%
% Reads results.dat — Columns:
%   Time Entropy Prob_A_0 Prob_B_0 rx_A ry_A rz_A rx_B ry_B rz_B
%============================================================

scenarios = {
    'scenario1_no_coupling',          'No Coupling  J=0,  \omega_A=1,  \omega_B=2';
    'scenario2_resonance',            'Resonance  \omega_A=\omega_B=1,  J=0.5';
    'scenario3_measurement',          'Measurement at T=10  |00\rangle';
    'scenario4_detuning',             'Off-Resonance  \omega_A=1,  \omega_B=5,  J=0.2';
    'scenario5_measurement_opposite', 'Opposite Poles + Measurement  |01\rangle,  T_{meas}=10';
    'case1_00',                       'Initial State |00\rangle';
    'case2_11',                       'Initial State |11\rangle';
    'case3_plusplus',                 'Initial State |++\rangle';
    'case4_custom_08_02',             'Custom  p_A=0.8,  p_B=0.2';
    'case5_bell',                     'Bell State  (\omega_A=\omega_B=1,  J=0.5)';
};

base_path = 'results';
FPS       = 20;     % slower playback
MAX_FRAMES = 500;

for k = 1:size(scenarios,1)
    fpath = fullfile(base_path, scenarios{k,1}, 'results.dat');
    if ~isfile(fpath); continue; end
    fprintf('\n=== %s ===\n', scenarios{k,2});

    data = readmatrix(fpath);
    t    = data(:,1);   S   = data(:,2);
    rxA  = data(:,5);   ryA = data(:,6);   rzA = data(:,7);
    rxB  = data(:,8);   ryB = data(:,9);   rzB = data(:,10);

    % Detect measurement
    dS = diff(S);
    [min_dS, meas_idx] = min(dS);
    has_measure = (min_dS < -0.05);

    % Downsample
    step   = max(1, floor(length(t)/MAX_FRAMES));
    frames = 1:step:length(t);

    %==============================================================
    % STYLE 1: Dual spheres in same 3D scene + real 3D bridge
    %==============================================================
    fprintf('  Rendering Style 1...\n');
    vpath  = fullfile(base_path, scenarios{k,1}, 'style1_dual_sphere.mp4');
    writer = VideoWriter(vpath,'MPEG-4');
    writer.FrameRate = FPS;  open(writer);

    fig = figure('Position',[50 50 1300 750],'Color',[0.05 0.05 0.12],'Visible','off');
    ax  = axes('Color','none'); hold on; axis equal; axis off;
    view(30, 18);

    SEP = 3.2;   % separation between sphere centers

    % Draw two static spheres
    [xs,ys,zs] = sphere(50);
    surf(xs-SEP, ys, zs, 'FaceAlpha',0.10, 'EdgeColor',[0.4 0.6 1.0], ...
         'EdgeAlpha',0.15, 'FaceColor',[0.3 0.5 1.0]);
    surf(xs+SEP, ys, zs, 'FaceAlpha',0.10, 'EdgeColor',[1.0 0.4 0.3], ...
         'EdgeAlpha',0.15, 'FaceColor',[1.0 0.4 0.3]);

    % Axes lines A
    for d = [1 -1]
        plot3([-SEP-1.4 -SEP+1.4],[0 0],[0 0],'Color',[1 1 1 0.3],'LineWidth',0.5);
        plot3([-SEP -SEP],[0 0],[-1.4 1.4],'Color',[1 1 1 0.3],'LineWidth',0.5);
    end
    % Axes lines B
    plot3([SEP-1.4 SEP+1.4],[0 0],[0 0],'Color',[1 1 1 0.3],'LineWidth',0.5);
    plot3([SEP SEP],[0 0],[-1.4 1.4],'Color',[1 1 1 0.3],'LineWidth',0.5);

    % Equator circles
    th = linspace(0,2*pi,120);
    plot3(-SEP+cos(th), sin(th), zeros(1,120),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');
    plot3(-SEP+cos(th), zeros(1,120), sin(th),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');
    plot3(SEP+cos(th),  sin(th), zeros(1,120),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');
    plot3(SEP+cos(th),  zeros(1,120), sin(th),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');

    % Labels
    text(-SEP, 0, 1.6, 'Qubit A', 'Color',[0.5 0.8 1.0], ...
         'FontSize',14,'FontWeight','bold','HorizontalAlignment','center');
    text( SEP, 0, 1.6, 'Qubit B', 'Color',[1.0 0.6 0.5], ...
         'FontSize',14,'FontWeight','bold','HorizontalAlignment','center');
    text(-SEP, 0,-1.65,'|1\rangle','Color','w','FontSize',10,'HorizontalAlignment','center');
    text(-SEP, 0, 1.65,'|0\rangle','Color','w','FontSize',10,'HorizontalAlignment','center');
    text( SEP, 0,-1.65,'|1\rangle','Color','w','FontSize',10,'HorizontalAlignment','center');
    text( SEP, 0, 1.65,'|0\rangle','Color','w','FontSize',10,'HorizontalAlignment','center');

    % Title
    htitle = title(ax, scenarios{k,2}, 'Color','w','FontSize',13, ...
                   'Interpreter','tex','FontWeight','bold');

    h_vA=[]; h_dA=[]; h_tA=[];
    h_vB=[]; h_dB=[]; h_tB=[];
    h_bridge=[]; h_info=[]; h_flash=[];
    measurement_done = false;

    for f = 1:length(frames)
        idx    = frames(f);
        fi     = frames(max(1,f-40):f);  % trail length
        s_norm = min(1, S(idx)/log(2));

        % Delete previous dynamic objects
        delete_if_valid(h_vA); delete_if_valid(h_dA); delete_if_valid(h_tA);
        delete_if_valid(h_vB); delete_if_valid(h_dB); delete_if_valid(h_tB);
        delete_if_valid(h_bridge); delete_if_valid(h_info); delete_if_valid(h_flash);

        % === Qubit A (blue) ===
        aX = -SEP; aY = 0; aZ = 0;
        h_vA = plot3([aX, aX+rxA(idx)],[aY, aY+ryA(idx)],[aZ, aZ+rzA(idx)], ...
                     'Color',[0.3 0.7 1.0],'LineWidth',3.5);
        h_dA = plot3(aX+rxA(idx), aY+ryA(idx), aZ+rzA(idx), 'o', ...
                     'MarkerSize',12,'MarkerFaceColor',[0.3 0.7 1.0], ...
                     'MarkerEdgeColor','w','LineWidth',1.5);
        h_tA = plot3(aX+rxA(fi), ryA(fi), rzA(fi), '-', ...
                     'LineWidth',1.2,'Color',[0.3 0.7 1.0 0.35]);

        % === Qubit B (red) ===
        bX = +SEP; bY = 0; bZ = 0;
        h_vB = plot3([bX, bX+rxB(idx)],[bY, bY+ryB(idx)],[bZ, bZ+rzB(idx)], ...
                     'Color',[1.0 0.4 0.3],'LineWidth',3.5);
        h_dB = plot3(bX+rxB(idx), bY+ryB(idx), bZ+rzB(idx), 'o', ...
                     'MarkerSize',12,'MarkerFaceColor',[1.0 0.4 0.3], ...
                     'MarkerEdgeColor','w','LineWidth',1.5);
        h_tB = plot3(bX+rxB(fi), ryB(fi), rzB(fi), '-', ...
                     'LineWidth',1.2,'Color',[1.0 0.4 0.3 0.35]);

        % === Bridge ===
        % Connects tip of A to tip of B
        tipAx = aX+rxA(idx); tipAy = ryA(idx); tipAz = rzA(idx);
        tipBx = bX+rxB(idx); tipBy = ryB(idx); tipBz = rzB(idx);

        % Color: gray (no entanglement) → gold → orange (max entanglement)
        br_color = (1-s_norm)*[0.5 0.5 0.5] + s_norm*[1.0 0.75 0.0];
        br_width = 1.5 + 7*s_norm;
        br_alpha = 0.2 + 0.8*s_norm;

        % Draw bridge as thick line + midpoint glow
        h_bridge(1) = plot3([tipAx, tipBx],[tipAy, tipBy],[tipAz, tipBz], '-', ...
                            'Color',[br_color, br_alpha],'LineWidth', br_width);
        % Midpoint glow dot
        mx = (tipAx+tipBx)/2; my = (tipAy+tipBy)/2; mz = (tipAz+tipBz)/2;
        h_bridge(2) = plot3(mx,my,mz,'o','MarkerSize',6+10*s_norm, ...
                            'MarkerFaceColor', br_color, ...
                            'MarkerEdgeColor','none');

        % === Measurement effect ===
        if has_measure && idx >= meas_idx && idx <= meas_idx + round(20/step)
            if ~measurement_done
                measurement_done = true;
            end
            flash_alpha = max(0, 1 - (idx-meas_idx)/(60/step));
            h_flash = text(0, 0, 1.75, '⚡ MEASUREMENT ⚡', ...
                          'Color',[1.0 0.2 0.2], 'FontSize',18, ...
                          'FontWeight','bold','HorizontalAlignment','center', ...
                          'BackgroundColor',[0.15 0.02 0.02]);
            % Freeze for extra frames at measurement
            if idx == meas_idx
                for rep = 1:25
                    writeVideo(writer, getframe(fig));
                end
            end
        end

        % === Info text ===
        h_info = text(-SEP-1.0, 0, -1.85, ...
                     sprintf('t = %.2f     S = %.4f     Entanglement = %3.0f%%', ...
                     t(idx), S(idx), 100*s_norm), ...
                     'Color',[0.85 0.85 0.85],'FontSize',11, ...
                     'HorizontalAlignment','left');

        writeVideo(writer, getframe(fig));
    end
    close(writer); close(fig);
    fprintf('    Saved: %s\n', vpath);

    %==============================================================
    % STYLE 2: Single sphere + distance vector (green dashed)
    %==============================================================
    fprintf('  Rendering Style 2...\n');
    vpath  = fullfile(base_path, scenarios{k,1}, 'style2_distance_vector.mp4');
    writer = VideoWriter(vpath,'MPEG-4');
    writer.FrameRate = FPS;  open(writer);

    fig = figure('Position',[100 100 800 750],'Color',[0.05 0.05 0.12],'Visible','off');
    ax  = axes('Color','none'); hold on; axis equal; axis off; view(40,22);

    [xs,ys,zs] = sphere(50);
    surf(xs,ys,zs,'FaceAlpha',0.09,'EdgeColor',[0.7 0.7 1.0], ...
         'EdgeAlpha',0.15,'FaceColor',[0.5 0.5 0.9]);
    plot3([-1.4 1.4],[0 0],[0 0],'Color',[1 1 1 0.4],'LineWidth',0.6);
    plot3([0 0],[0 0],[-1.4 1.4],'Color',[1 1 1 0.4],'LineWidth',0.6);
    plot3(cos(th),sin(th),zeros(1,120),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');
    plot3(cos(th),zeros(1,120),sin(th),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');
    text(0,0, 1.55,'|0\rangle','Color','w','FontSize',11,'HorizontalAlignment','center');
    text(0,0,-1.55,'|1\rangle','Color','w','FontSize',11,'HorizontalAlignment','center');
    title(scenarios{k,2},'Color','w','FontSize',12,'Interpreter','tex','FontWeight','bold');

    h_vA=[]; h_dA=[]; h_tA=[];
    h_vB=[]; h_dB=[]; h_tB=[];
    h_dist=[]; h_info=[]; h_flash=[];

    for f = 1:length(frames)
        idx = frames(f);
        fi  = frames(max(1,f-40):f);

        delete_if_valid(h_vA); delete_if_valid(h_dA); delete_if_valid(h_tA);
        delete_if_valid(h_vB); delete_if_valid(h_dB); delete_if_valid(h_tB);
        delete_if_valid(h_dist); delete_if_valid(h_info); delete_if_valid(h_flash);

        h_vA = plot3([0 rxA(idx)],[0 ryA(idx)],[0 rzA(idx)], ...
                     'Color',[0.3 0.7 1.0],'LineWidth',3);
        h_dA = plot3(rxA(idx),ryA(idx),rzA(idx),'o', ...
                     'MarkerSize',11,'MarkerFaceColor',[0.3 0.7 1.0],'MarkerEdgeColor','w');
        h_vB = plot3([0 rxB(idx)],[0 ryB(idx)],[0 rzB(idx)], ...
                     'Color',[1.0 0.4 0.3],'LineWidth',3);
        h_dB = plot3(rxB(idx),ryB(idx),rzB(idx),'o', ...
                     'MarkerSize',11,'MarkerFaceColor',[1.0 0.4 0.3],'MarkerEdgeColor','w');
        h_tA = plot3(rxA(fi),ryA(fi),rzA(fi),'-','LineWidth',1.0,'Color',[0.3 0.7 1.0 0.3]);
        h_tB = plot3(rxB(fi),ryB(fi),rzB(fi),'-','LineWidth',1.0,'Color',[1.0 0.4 0.3 0.3]);

        dist     = norm([rxB(idx)-rxA(idx), ryB(idx)-ryA(idx), rzB(idx)-rzA(idx)]);
        s_norm   = min(1, S(idx)/log(2));
        gc       = (1-s_norm)*[0.3 0.9 0.3] + s_norm*[1.0 0.8 0.0];
        h_dist   = plot3([rxA(idx) rxB(idx)],[ryA(idx) ryB(idx)],[rzA(idx) rzB(idx)], ...
                         '--','Color',[gc 0.9],'LineWidth',1.5+3*s_norm);

        if has_measure && idx >= meas_idx && idx <= meas_idx + round(20/step)
            h_flash = text(0, 0, 1.75,'⚡ MEASUREMENT ⚡','Color',[1.0 0.2 0.2], ...
                          'FontSize',15,'FontWeight','bold','HorizontalAlignment','center');
            if idx == meas_idx
                for rep = 1:25; writeVideo(writer,getframe(fig)); end
            end
        end

        h_info = text(-1.3,0,-1.65, ...
                     sprintf('t=%.2f   S=%.4f   |A-B|=%.3f', t(idx),S(idx),dist), ...
                     'Color',[0.85 0.85 0.85],'FontSize',10);

        writeVideo(writer, getframe(fig));
    end
    close(writer); close(fig);
    fprintf('    Saved: %s\n', vpath);

    %==============================================================
    % STYLE 3: Single sphere + live entropy graph
    %==============================================================
    fprintf('  Rendering Style 3...\n');
    vpath  = fullfile(base_path, scenarios{k,1}, 'style3_sphere_graph.mp4');
    writer = VideoWriter(vpath,'MPEG-4');
    writer.FrameRate = FPS;  open(writer);

    fig = figure('Position',[100 50 850 950],'Color',[0.05 0.05 0.12],'Visible','off');

    ax_s = axes('Position',[0.05 0.3 0.90 0.66],'Color','none');
    hold(ax_s,'on'); axis(ax_s,'equal'); axis(ax_s,'off'); view(ax_s,40,22);

    surf(ax_s,xs,ys,zs,'FaceAlpha',0.09,'EdgeColor',[0.7 0.7 1.0], ...
         'EdgeAlpha',0.15,'FaceColor',[0.5 0.5 0.9]);
    plot3(ax_s,[-1.4 1.4],[0 0],[0 0],'Color',[1 1 1 0.4],'LineWidth',0.6);
    plot3(ax_s,[0 0],[0 0],[-1.4 1.4],'Color',[1 1 1 0.4],'LineWidth',0.6);
    plot3(ax_s,cos(th),sin(th),zeros(1,120),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');
    plot3(ax_s,cos(th),zeros(1,120),sin(th),'Color',[1 1 1 0.3],'LineWidth',0.4,'LineStyle',':');
    text(ax_s,0,0, 1.55,'|0\rangle','Color','w','FontSize',11,'HorizontalAlignment','center');
    text(ax_s,0,0,-1.55,'|1\rangle','Color','w','FontSize',11,'HorizontalAlignment','center');
    title(ax_s,scenarios{k,2},'Color','w','FontSize',12,'Interpreter','tex','FontWeight','bold');
    % Legend proxies (explicit handles so only these appear in legend)
    h_pA = plot3(ax_s,NaN,NaN,NaN,'-','Color',[0.3 0.7 1.0],'LineWidth',2.5);
    h_pB = plot3(ax_s,NaN,NaN,NaN,'-','Color',[1.0 0.4 0.3],'LineWidth',2.5);
    lg = legend(ax_s,[h_pA h_pB],{'Qubit A','Qubit B'}, ...
                'Location','northeast','TextColor','w','FontSize',10);
    lg.Color = [0.1 0.1 0.18];

    ax_g = axes('Position',[0.10 0.05 0.85 0.22]);
    ax_g.Color      = [0.08 0.08 0.15];
    ax_g.XColor     = 'w'; ax_g.YColor = 'w';
    hold(ax_g,'on');
    yline(ax_g,log(2),'--','Color',[1 0.8 0],'LineWidth',1.2,'Label','ln(2)');
    ylim(ax_g,[0 log(2)*1.25]); xlim(ax_g,[t(1) t(end)]);
    xlabel(ax_g,'Time','Color','w'); ylabel(ax_g,'S','Color','w');
    title(ax_g,'Von Neumann Entropy','Color','w','FontSize',10);
    grid(ax_g,'on'); ax_g.GridColor = [0.3 0.3 0.4];
    if has_measure
        xline(ax_g,t(meas_idx),'--','Color',[1 0.3 0.3],'LineWidth',1.2,'Label','T_{meas}');
    end

    h_vA=[]; h_dA=[]; h_tA=[];
    h_vB=[]; h_dB=[]; h_tB=[];
    h_Sline=[]; h_Sdot=[]; h_vline=[];
    h_info=[]; h_flash=[];

    for f = 1:length(frames)
        idx = frames(f);
        fi  = frames(max(1,f-40):f);

        delete_if_valid(h_vA); delete_if_valid(h_dA); delete_if_valid(h_tA);
        delete_if_valid(h_vB); delete_if_valid(h_dB); delete_if_valid(h_tB);
        delete_if_valid(h_Sline); delete_if_valid(h_Sdot); delete_if_valid(h_vline);
        delete_if_valid(h_info); delete_if_valid(h_flash);

        axes(ax_s);
        h_vA = plot3([0 rxA(idx)],[0 ryA(idx)],[0 rzA(idx)], ...
                     'Color',[0.3 0.7 1.0],'LineWidth',3);
        h_dA = plot3(rxA(idx),ryA(idx),rzA(idx),'o', ...
                     'MarkerSize',11,'MarkerFaceColor',[0.3 0.7 1.0],'MarkerEdgeColor','w');
        h_vB = plot3([0 rxB(idx)],[0 ryB(idx)],[0 rzB(idx)], ...
                     'Color',[1.0 0.4 0.3],'LineWidth',3);
        h_dB = plot3(rxB(idx),ryB(idx),rzB(idx),'o', ...
                     'MarkerSize',11,'MarkerFaceColor',[1.0 0.4 0.3],'MarkerEdgeColor','w');
        h_tA = plot3(rxA(fi),ryA(fi),rzA(fi),'-','LineWidth',1.0,'Color',[0.3 0.7 1.0 0.3]);
        h_tB = plot3(rxB(fi),ryB(fi),rzB(fi),'-','LineWidth',1.0,'Color',[1.0 0.4 0.3 0.3]);

        s_norm = min(1, S(idx)/log(2));
        h_info = text(-1.3,0,-1.65, ...
                     sprintf('t=%.2f   S=%.4f   Entanglement=%3.0f%%',t(idx),S(idx),100*s_norm), ...
                     'Color',[0.85 0.85 0.85],'FontSize',10);

        if has_measure && idx >= meas_idx && idx <= meas_idx + round(20/step)
            h_flash = text(0, 0, 1.75,'⚡ MEASUREMENT ⚡','Color',[1.0 0.2 0.2], ...
                          'FontSize',16,'FontWeight','bold','HorizontalAlignment','center');
            if idx == meas_idx
                for rep = 1:25; writeVideo(writer,getframe(fig)); end
            end
        end

        axes(ax_g);
        fi_all  = 1:idx;
        h_Sline = plot(ax_g,t(fi_all),S(fi_all),'-','Color',[0.85 0.4 1.0],'LineWidth',2);
        h_Sdot  = plot(ax_g,t(idx),S(idx),'o','MarkerSize',8, ...
                       'MarkerFaceColor',[0.85 0.4 1.0],'MarkerEdgeColor','w');
        h_vline = xline(ax_g,t(idx),'-','Color',[0.6 0.6 0.6 0.5],'LineWidth',0.8);

        drawnow;
        writeVideo(writer, getframe(fig));
    end
    close(writer); close(fig);
    fprintf('    Saved: %s\n', vpath);

end

disp('All animations done.');

%============================================================
function delete_if_valid(h)
    if ~isempty(h)
        for i = 1:length(h)
            try; if isvalid(h(i)); delete(h(i)); end; catch; end
        end
    end
end
