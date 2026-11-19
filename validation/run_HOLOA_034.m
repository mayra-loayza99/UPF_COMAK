% RUN_HOLOA_034 - IK -> COMAK -> Joint Mechanics para HOLOA_034 (sujeto
% DIRECTO, side='r', sin espejo: OA derecha + datos reales de la pierna
% derecha, igual que HOLOA_002/033/037). Primera simulacion sobre datos
% extraidos con el extractor .mdx (COMAK/python/extraction/), para
% verificar que la extraccion funciona de punta a punta.
%
% Ventana temporal = ciclo completo de la pierna derecha: eRHS(1)=7.14 a
% eRHS(2)=8.34 (Event_sequences_HOLOA_ID_34.emt), mismo patron que
% HOLOA_002 (eRHS(1) a eRHS(2)).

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
motion_file   = [subject_data '/walking/W8_HOLOA_ID_034.trc'];
ext_load_file = [subject_data '/walking/external_loads.xml'];
ik_dir        = [results_root '/comak_inverse_kinematics'];
comak_dir     = [results_root '/comak'];
jm_dir        = [results_root '/joint_mechanics'];

assert(isfile(model_file),    'Modelo no encontrado: %s', model_file);
assert(isfile(motion_file),   'TRC no encontrado: %s', motion_file);
assert(isfile(ext_load_file), 'External loads no encontrado: %s', ext_load_file);
if ~isfolder(ik_dir),    mkdir(ik_dir);    end
if ~isfolder(comak_dir), mkdir(comak_dir); end
if ~isfolder(jm_dir),    mkdir(jm_dir);    end

fprintf('\n=== RUN_HOLOA_034  %s ===\n', datestr(now));
fprintf('model: %s\nmotion: %s\next loads: %s\ntime: %g - %g\n', model_file, motion_file, ext_load_file, time_start, time_stop);

%% ---- 1. IK ----------------------------------------------------------------
t_ik = tic;
run_ik(model_file, motion_file, ik_dir, numeric_id, project_id, results_basename, ...
       time_start, time_stop, side);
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

%% ---- 3. Joint Mechanics (con VTP para visualizacion) ----------------------
t_jm = tic;
run_joint_mechanics(model_file, comak_dir, jm_dir, numeric_id, project_id, results_basename, ...
                    time_start, time_stop, true);
elapsed_jm = toc(t_jm);
forces = [jm_dir '/' results_basename '_ForceReporter_forces.sto'];
assert(isfile(forces), 'Joint Mechanics no genero %s', forces);
info = dir(forces);
assert(info.bytes > 1000, 'Joint Mechanics genero un .sto sospechosamente pequeno (%d bytes)', info.bytes);
fprintf('\n JM OK: %.1f s, %s (%d bytes)\n', elapsed_jm, forces, info.bytes);

fprintf('\n=== RUN_HOLOA_034 finalizado %s ===\n', datestr(now));
