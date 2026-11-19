% RUN_HOLOA_114_MIRROR_PLOTS - Genera las graficas de joint mechanics
% (GIF animado + contact forces/reaction moments/CoP + kinematics
% tibiofemoral/patelofemoral) para HOLOA_114_mirror, replicando el mismo
% conjunto usado para STRATO_001_mirror (ver logs/plot_jm_STRATO_001_mirror.log,
% logs/plot_kinematics_STRATO_001_mirror.log). Basado en el patron de
% PLOT_AFTER_PARAVIEW.m, adaptado a rutas explicitas (naming _mirror).
%
% NO incluye plot_primary_coordinates_vs_mocap (comparacion contra MoCap real):
% el sujeto es un mirror de la pierna izquierda real hacia el modelo derecho,
% así que no habria una señal de MoCap real del lado derecho con la que
% comparar de forma valida. Tampoco incluye activations/EMG (fuera del pedido
% "graficas de Paraview" = mecanica de contacto + cinematica).

project_id = 'HOLOA';
numeric_id = '114_mirror';
BW = 72.9;   % kg, de COMAK/data/HOLOA_114/Masses_HOLOA_114.emt (mTB)

comak_root = 'D:/mayra/Descargas/UPF_COMAK/COMAK';
matlab_scripts_dir = [comak_root '/matlab_scripts'];
addpath(matlab_scripts_dir);
cd(matlab_scripts_dir);   % necesario: rutas relativas '../results/...' dentro de estas funciones

forces_file = [comak_root '/results/' project_id '_' numeric_id '/joint_mechanics/walking_' numeric_id '_ForceReporter_forces.sto'];
gif_save_path = [comak_root '/results/' project_id '_' numeric_id '/graphics/paraview'];

assert(isfile(forces_file), 'No se encuentra %s', forces_file);
if ~isfolder(gif_save_path), mkdir(gif_save_path); end

fprintf('\n=== RUN_HOLOA_114_MIRROR_PLOTS  %s ===\n', datestr(now));

create_animated_joint_mechanics_gif(project_id, numeric_id, forces_file, BW, gif_save_path);
fprintf(' GIF animado OK: %s\n', gif_save_path);

plot_joint_mechanics_extended(project_id, numeric_id, forces_file, BW);
fprintf(' Extended joint mechanics OK: %s/results/%s_%s/graphics/extended_joint_mechanics\n', comak_root, project_id, numeric_id);

plot_kinematics(numeric_id, project_id);
fprintf(' Kinematics OK: %s/results/%s_%s/graphics/kinematics\n', comak_root, project_id, numeric_id);

fprintf('\n=== RUN_HOLOA_114_MIRROR_PLOTS finalizado %s ===\n', datestr(now));
