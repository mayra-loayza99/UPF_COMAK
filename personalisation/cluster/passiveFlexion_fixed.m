% Copia parametrizada para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\passiveFlexion_fixed.m; cambios: lineas 8, 9 y 12 originales (workDir, model_file y addpath con rutas D:\ y nombre HOLOA_004) sustituidas por getenv('PERS_ROOT') y getenv('SUBJ'); el resto es identico al original.
% Passive flexion check (step 8) for a personalised knee (left or right).
% Based on the lab's examplePassiveFlexion.m (right knee only). Changes: side switch, paths,
% JAM runtime init, results kept in <subject folder>\passive_flexion, and a kinematics plot at the end.
clc; clear; close all;

%% Settings
PERS_ROOT = getenv('PERS_ROOT');
SUBJ      = getenv('SUBJ');
assert(~isempty(PERS_ROOT), 'PERS_ROOT is not set (see env.sh.example)');
assert(~isempty(SUBJ), 'SUBJ is not set (export SUBJ=<subject> before launching MATLAB)');
side       = 'r';   % 'l' or 'r' (edit)
workDir    = fullfile(PERS_ROOT, 'lote_prepers', SUBJ, 'work', SUBJ);   % subject folder
model_file = fullfile(workDir, [SUBJ '_personalised_final.osim']);
max_knee_flex = 90;      % deg

addpath(fullfile(PERS_ROOT, 'lote_prepers', SUBJ, 'work', 'matlab_tools'));
initializeOpenSimJAM();
import org.opensim.modeling.*
Logger.setLevelString('Info');

outRoot = fullfile(workDir, 'passive_flexion');
results_basename    = 'passive_flexion';
input_dir           = fullfile(outRoot, 'inputs');
forsim_result_dir   = fullfile(outRoot, 'results', 'forsim');
jnt_mech_result_dir = fullfile(outRoot, 'results', 'joint-mechanics');
for d = {input_dir, forsim_result_dir, jnt_mech_result_dir}
    if ~exist(d{1},'dir'), mkdir(d{1}); end
end

%% Create input file: settle 0.5 s, then flex 0 -> 90 deg over 2 s
prescribed_coord_file = fullfile(input_dir, 'prescribed_coordinates.sto');
time_step = 0.01; settle_duration = 0.5; flex_duration = 2;
settle_time = 0 : time_step : settle_duration;
flex_time   = settle_duration + time_step : time_step : flex_duration + settle_duration;
time = [settle_time, flex_time];
time_points = [0, settle_duration, settle_duration + flex_duration];
smooth_knee_flex = interp1(time_points, [0, 0, max_knee_flex], time, 'pchip');

prescribed_coord_data.(['knee_flex_' side]) = smooth_knee_flex';
prescribed_coord_data.time = time;
prescribed_coord_data.pelvis_tilt = ones(numel(time),1)*90;
STOFileAdapter().write(osimTableFromStruct(prescribed_coord_data), prescribed_coord_file);

%% ForsimTool
secondary = {['knee_' side '/knee_add_' side], ['knee_' side '/knee_rot_' side], ...
             ['knee_' side '/knee_tx_' side],  ['knee_' side '/knee_ty_' side], ['knee_' side '/knee_tz_' side], ...
             ['pf_' side '/pf_flex_' side], ['pf_' side '/pf_rot_' side], ['pf_' side '/pf_tilt_' side], ...
             ['pf_' side '/pf_tx_' side],   ['pf_' side '/pf_ty_' side],  ['pf_' side '/pf_tz_' side]};

forsim = ForsimTool();
forsim.set_model_file(model_file);
forsim.set_results_directory(forsim_result_dir);
forsim.set_results_file_basename(results_basename);
forsim.set_start_time(-1);
forsim.set_stop_time(-1);
forsim.set_integrator_accuracy(1e-2);   % note: 1e-6 for research
forsim.set_constant_muscle_control(0.02);
forsim.set_ignore_activation_dynamics(true);
forsim.set_ignore_tendon_compliance(true);
for i = 1:numel(secondary)
    forsim.set_unconstrained_coordinates(i-1, ['/jointset/' secondary{i}]);
end
forsim.set_prescribed_coordinates_file(prescribed_coord_file);
forsim.set_verbose(2);
forsim.set_use_visualizer(false);
forsim.print(fullfile(input_dir, 'forsim_settings.xml'));
disp('Running Forsim Tool...'); forsim.run();

%% JointMechanicsTool (contact pressure + vtp files for Paraview)
jnt_mech = JointMechanicsTool();
jnt_mech.set_model_file(model_file);
jnt_mech.set_input_states_file(fullfile(forsim_result_dir, [results_basename '_states.sto']));
jnt_mech.set_results_file_basename(results_basename);
jnt_mech.set_results_directory(jnt_mech_result_dir);
jnt_mech.set_start_time(-1);
jnt_mech.set_stop_time(-1);
jnt_mech.set_normalize_to_cycle(false);
jnt_mech.set_contacts(0,'all');
jnt_mech.set_ligaments(0,'none');
jnt_mech.set_muscles(0,'none');
jnt_mech.set_attached_geometry_bodies(0, ['/bodyset/femur_distal_' side]);
jnt_mech.set_attached_geometry_bodies(1, ['/bodyset/tibia_proximal_' side]);
jnt_mech.set_attached_geometry_bodies(2, ['/bodyset/patella_' side]);
jnt_mech.set_output_orientation_frame('ground');
jnt_mech.set_output_position_frame('ground');
jnt_mech.set_write_vtp_files(true);
jnt_mech.set_write_h5_file(false);
jnt_mech.set_h5_kinematics_data(false);
jnt_mech.set_h5_states_data(false);
jnt_mech.print(fullfile(input_dir, 'joint_mechanics_settings.xml'));
disp('Running JointMechanicsTool...'); jnt_mech.run();

%% Plot: secondary knee/patella kinematics vs knee flexion
% Smooth curves without jumps = cartilage contact and ligaments behave; jumps or
% drift during the settle phase point to mesh normals or ligament settings.
tbl = TimeSeriesTable(fullfile(forsim_result_dir, [results_basename '_states.sto']));
labels = arrayfun(@(i) char(tbl.getColumnLabel(i)), 0:tbl.getNumColumns()-1, 'UniformOutput', false);
tcol = tbl.getIndependentColumn();
t = arrayfun(@(i) tcol.get(i), 0:tbl.getNumRows()-1)';
getCol = @(name) tbl.getDependentColumn(labels{contains(labels, ['/' name '/value'])}).getAsMat();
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
    plot(flexDeg(~isFlex), y(~isFlex), 'o', 'MarkerSize', 3);      % settle phase at 0 deg
    title(cname, 'Interpreter','none', 'FontWeight','normal'); ylabel(u);
end
xlabel(tl, 'Knee flexion (deg)');
title(tl, 'Personalised model | passive flexion (line = flexion, dots = settle phase)');
legend({'flexion','settle'}, 'Location','best');
exportgraphics(gcf, fullfile(outRoot, 'passive_flexion_kinematics.png'), 'Resolution', 130);   % added: figure is lost in -batch mode
fprintf('Done. Results in %s\nOpen the vtp files in %s with Paraview to see contact.\n', outRoot, jnt_mech_result_dir);
