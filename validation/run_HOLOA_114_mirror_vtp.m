% RUN_HOLOA_114_MIRROR_VTP - Re-ejecuta Joint Mechanics con print_vtp=true
% para HOLOA_114_mirror (side='r'), reusando el COMAK ya validado
% (results/HOLOA_114_mirror/comak/walking_114_mirror_states.sto,
% generado 2026-09-24 con el TRC corregido). Mismo patron que
% validation/run_joint_mechanics_only.m / run_HOLOA_114_mirror.m,
% solo cambia print_vtp.

project_id       = 'HOLOA';
numeric_id       = '114_mirror';
results_basename = 'walking_114_mirror';

jm_start = 6.184;  jm_stop = 7.252;   % identico a comak_settings.xml / run_HOLOA_114_mirror.m

comak_root = 'D:/mayra/Descargas/UPF_COMAK/COMAK';
matlab_scripts_dir = [comak_root '/matlab_scripts'];
addpath(matlab_scripts_dir);
cd(matlab_scripts_dir);

model_file       = [comak_root '/data/HOLOA_114/model/model_HOLOA_114_mirror.osim'];
comak_dir        = [comak_root '/results/' project_id '_' numeric_id '/comak'];
jm_dir           = [comak_root '/results/' project_id '_' numeric_id '/joint_mechanics'];
input_states_file = [comak_dir '/' results_basename '_states.sto'];

assert(isfile(model_file), 'Modelo no encontrado: %s', model_file);
assert(isfile(input_states_file), 'States de COMAK no encontrado: %s', input_states_file);
if ~isfolder(jm_dir), mkdir(jm_dir); end

fprintf('\n=== RUN_HOLOA_114_MIRROR_VTP  %s ===\n', datestr(now));
fprintf('model: %s\nstates: %s\n', model_file, input_states_file);

t_jm = tic;
run_joint_mechanics(model_file, comak_dir, jm_dir, numeric_id, project_id, results_basename, ...
                    jm_start, jm_stop, true);
elapsed_jm = toc(t_jm);

forces = [jm_dir '/' results_basename '_ForceReporter_forces.sto'];
assert(isfile(forces), 'Joint Mechanics no genero %s', forces);
vtp = dir([jm_dir '/*.vtp']);
assert(~isempty(vtp), 'No se generaron archivos .vtp en %s', jm_dir);
fprintf('\n JM+VTP OK: %.1f s, %d archivos .vtp en %s\n', elapsed_jm, numel(vtp), jm_dir);
fprintf('\n=== RUN_HOLOA_114_MIRROR_VTP finalizado %s ===\n', datestr(now));
