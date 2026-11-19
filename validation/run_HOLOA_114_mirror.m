% RUN_HOLOA_114_MIRROR - IK -> COMAK -> Joint Mechanics de HOLOA_114_mirror (side='r').
% Relanzamiento (2026-09-24) tras corregir el marcador l.heel del TRC original
% (ver notes/ y validation/heel_check). Scale y standing_mirror no cambian.
% Replica el patron de run_ik_only.m / run_comak_only.m / run_joint_mechanics_only.m
% (asserts post-run, porque run_ik/run_comak/run_joint_mechanics no lo hacen solos).
%
% Uso: matlab -batch "run('D:/mayra/Descargas/UPF_COMAK/validation/run_HOLOA_114_mirror.m')"

project_id       = 'HOLOA';
numeric_id       = '114_mirror';
results_basename = 'walking_114_mirror';
side             = 'r';
contact_energy_weight = 100;

% Ventanas identicas a COMAK/inputs/HOLOA_114_mirror/*.xml
ik_start = 6.182;  ik_stop = 7.252;      % comak_inverse_kinematics_settings.xml L123
jm_start = 6.184;  jm_stop = 7.252;      % comak_settings.xml L19,21

comak_root = 'D:/mayra/Descargas/UPF_COMAK/COMAK';
matlab_scripts_dir = [comak_root '/matlab_scripts'];
addpath(matlab_scripts_dir);
cd(matlab_scripts_dir);   % rutas relativas '../inputs/...' dentro de run_ik/run_comak/run_joint_mechanics

subject_data  = [comak_root '/data/HOLOA_114'];
results_root  = [comak_root '/results/' project_id '_' numeric_id];
model_file    = [subject_data '/model/model_HOLOA_114_mirror.osim'];
motion_file   = [subject_data '/walking_mirror/W16_HOLOA_ID_114_mirror.trc'];
ext_load_file = [subject_data '/walking_mirror/external_loads_mirror.xml'];
ik_dir        = [results_root '/comak_inverse_kinematics'];
comak_dir     = [results_root '/comak'];
jm_dir        = [results_root '/joint_mechanics'];

assert(isfile(model_file),    'Modelo no encontrado: %s', model_file);
assert(isfile(motion_file),   'TRC espejado no encontrado: %s', motion_file);
assert(isfile(ext_load_file), 'External loads no encontrado: %s', ext_load_file);
if ~isfolder(ik_dir),    mkdir(ik_dir);    end
if ~isfolder(comak_dir), mkdir(comak_dir); end
if ~isfolder(jm_dir),    mkdir(jm_dir);    end

fprintf('\n=== RUN_HOLOA_114_MIRROR  %s ===\n', datestr(now));
fprintf('model: %s\nmotion: %s\next loads: %s\n', model_file, motion_file, ext_load_file);

%% ---- 1. IK ----------------------------------------------------------------
t_ik = tic;
run_ik(model_file, motion_file, ik_dir, numeric_id, project_id, results_basename, ...
       ik_start, ik_stop, side);
elapsed_ik = toc(t_ik);
ik_mot = [ik_dir '/' results_basename '_ik.mot'];
assert(isfile(ik_mot), 'IK no genero %s (run_ik traga excepciones: revisar log)', ik_mot);
info = dir(ik_mot);
assert(info.bytes > 10000, 'IK genero un .mot sospechosamente pequeno (%d bytes)', info.bytes);
fprintf('\n IK OK: %.1f s, %s (%d bytes)\n', elapsed_ik, ik_mot, info.bytes);

%% ---- 2. COMAK -------------------------------------------------------------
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

%% ---- 3. Joint Mechanics ---------------------------------------------------
t_jm = tic;
run_joint_mechanics(model_file, comak_dir, jm_dir, numeric_id, project_id, results_basename, ...
                    jm_start, jm_stop, false);
elapsed_jm = toc(t_jm);
forces = [jm_dir '/' results_basename '_ForceReporter_forces.sto'];
assert(isfile(forces), 'Joint Mechanics no genero %s', forces);
info = dir(forces);
assert(info.bytes > 1000, 'Joint Mechanics genero un .sto sospechosamente pequeno (%d bytes)', info.bytes);
fprintf('\n JM OK: %.1f s, %s (%d bytes)\n', elapsed_jm, forces, info.bytes);

fprintf('\n=== RUN_HOLOA_114_MIRROR finalizado %s ===\n', datestr(now));
