% Copia parametrizada para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\passiveFlexion_plot_only.m; cambios: linea 6 original (workDir con ruta D:\ de HOLOA_004) sustituida por getenv('PERS_ROOT') y getenv('SUBJ'); el titulo de la linea 44 usa SUBJ en vez del literal 'HOLOA_004'; el resto es identico al original.
% Plot-only version of the plot block of passiveFlexion_fixed.m (step 8), without Java access.
% Reason: tcol.get(i) failed after JointMechanicsTool in the full run (log step8_passive_flexion.log, line 95).
% Reads passive_flexion_states.sto as text. No Forsim / JM rerun.
clc; clear; close all;
side = 'r';
PERS_ROOT = getenv('PERS_ROOT');
SUBJ      = getenv('SUBJ');
assert(~isempty(PERS_ROOT), 'PERS_ROOT is not set (see env.sh.example)');
assert(~isempty(SUBJ), 'SUBJ is not set (export SUBJ=<subject> before launching MATLAB)');
workDir = fullfile(PERS_ROOT, 'lote_prepers', SUBJ, 'work', SUBJ);
outRoot = fullfile(workDir, 'passive_flexion');
forsim_result_dir = fullfile(outRoot, 'results', 'forsim');
results_basename = 'passive_flexion';
settle_duration = 0.5;
secondary = {['knee_' side '/knee_add_' side], ['knee_' side '/knee_rot_' side], ...
             ['knee_' side '/knee_tx_' side],  ['knee_' side '/knee_ty_' side], ['knee_' side '/knee_tz_' side], ...
             ['pf_' side '/pf_flex_' side], ['pf_' side '/pf_rot_' side], ['pf_' side '/pf_tilt_' side], ...
             ['pf_' side '/pf_tx_' side],   ['pf_' side '/pf_ty_' side],  ['pf_' side '/pf_tz_' side]};

f = fullfile(forsim_result_dir, [results_basename '_states.sto']);
fid = fopen(f); nh = 0;
while true
    s = fgetl(fid); nh = nh + 1;
    if ~ischar(s), error('endheader not found'); end
    if strcmp(strtrim(s), 'endheader'), break; end
end
hdr = strsplit(strtrim(fgetl(fid)), sprintf('\t')); fclose(fid);
D = readmatrix(f, 'FileType','text', 'NumHeaderLines', nh+1, 'Delimiter', '\t');
fprintf('rows %d, cols %d, labels %d\n', size(D,1), size(D,2), numel(hdr));
assert(size(D,2) == numel(hdr), 'column count mismatch');
t = D(:,1);
getCol = @(name) D(:, find(contains(hdr, ['/' name '/value'])));
flexDeg = rad2deg(getCol(['knee_flex_' side]));
isFlex  = t > settle_duration;

figure('Name','Passive flexion - secondary kinematics','Color','w','Units','normalized','Position',[0.05 0.1 0.9 0.75]);
tl = tiledlayout(3, 4, 'TileSpacing','compact','Padding','compact');
for i = 1:numel(secondary)
    parts = strsplit(secondary{i}, '/'); cname = parts{2};
    y = getCol(cname);
    if contains(cname, {'_tx_','_ty_','_tz_'}), y = y*1000; u = 'mm'; else, y = rad2deg(y); u = 'deg'; end
    nexttile; hold on; grid on; box on
    plot(flexDeg(isFlex), y(isFlex), 'LineWidth', 1.5);
    plot(flexDeg(~isFlex), y(~isFlex), 'o', 'MarkerSize', 3);
    title(cname, 'Interpreter','none', 'FontWeight','normal'); ylabel(u);
end
xlabel(tl, 'Knee flexion (deg)');
title(tl, [SUBJ ' personalised model | passive flexion (line = flexion, dots = settle phase)'], 'Interpreter','none');
exportgraphics(gcf, fullfile(outRoot, 'passive_flexion_kinematics.png'), 'Resolution', 130);
fprintf('Done. Figure in %s\n', outRoot);
