% RUN_HOLOA_034_COMAK_JM - Corre solo COMAK + Joint Mechanics para HOLOA_034,
% reusando el IK ya validado (results/HOLOA_034/comak_inverse_kinematics/,
% generado 2026-09-26, no depende del GRF asi que sigue siendo valido).
% Relanzamiento tras corregir el bug off-by-one de nColumns en
% COMAK/python/extraction/writers.py (write_grf_mot) que rompia el
% parseo del external_loads .mot en OpenSim (Storage: Inconsistent
% headers -> GCVSPLUtil exception en Frame 1).

project_id       = 'HOLOA';
numeric_id       = '034';
results_basename = 'walking_034';
side             = 'r';
contact_energy_weight = 100;

time_start = 7.14;
time_stop  = 8.34;

comak_root = 'D:/mayra/Descargas/UPF_COMAK/COMAK';
matlab_scripts_dir = [comak_root '/matlab_scripts'];
addpath(matlab_scripts_dir);
cd(matlab_scripts_dir);

subject_data  = [comak_root '/data/HOLOA_034'];
results_root  = [comak_root '/results/' project_id '_' numeric_id];
model_file    = [subject_data '/model/model_HOLOA_034.osim'];
ext_load_file = [subject_data '/walking/external_loads.xml'];
comak_dir     = [results_root '/comak'];
jm_dir        = [results_root '/joint_mechanics'];
ik_mot        = [results_root '/comak_inverse_kinematics/' results_basename '_ik.mot'];

assert(isfile(model_file),    'Modelo no encontrado: %s', model_file);
assert(isfile(ext_load_file), 'External loads no encontrado: %s', ext_load_file);
assert(isfile(ik_mot),        'IK previo no encontrado: %s', ik_mot);
if ~isfolder(comak_dir), mkdir(comak_dir); end
if ~isfolder(jm_dir),    mkdir(jm_dir);    end

fprintf('\n=== RUN_HOLOA_034_COMAK_JM  %s ===\n', datestr(now));
fprintf('model: %s\next loads: %s\nik (reused): %s\n', model_file, ext_load_file, ik_mot);

%% ---- COMAK -----------------------------------------------------------
t_comak = tic;
run_comak(model_file, ext_load_file, comak_dir, numeric_id, project_id, results_basename, ...
          -1, -1, contact_energy_weight, false, [], 0, [], side);
elapsed_comak = toc(t_comak);
states = [comak_dir '/' results_basename '_states.sto'];
assert(isfile(states), 'COMAK no genero %s', states);
info = dir(states);
assert(info.bytes > 10000, 'COMAK genero un .sto vacio (%d bytes)', info.bytes);
assert(elapsed_comak > 60, 'COMAK termino en %.1f s - sospechosamente rapido', elapsed_comak);
fprintf('\n COMAK OK: %.1f s, %s (%d bytes)\n', elapsed_comak, states, info.bytes);

%% ---- Joint Mechanics (con VTP) ----------------------------------------
t_jm = tic;
run_joint_mechanics(model_file, comak_dir, jm_dir, numeric_id, project_id, results_basename, ...
                    time_start, time_stop, true);
elapsed_jm = toc(t_jm);
forces = [jm_dir '/' results_basename '_ForceReporter_forces.sto'];
assert(isfile(forces), 'Joint Mechanics no genero %s', forces);
info = dir(forces);
assert(info.bytes > 1000, 'Joint Mechanics genero un .sto sospechosamente pequeno (%d bytes)', info.bytes);
fprintf('\n JM OK: %.1f s, %s (%d bytes)\n', elapsed_jm, forces, info.bytes);

fprintf('\n=== RUN_HOLOA_034_COMAK_JM finalizado %s ===\n', datestr(now));
