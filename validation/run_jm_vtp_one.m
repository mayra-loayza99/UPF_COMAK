% RUN_JM_VTP_ONE — Re-ejecuta Joint Mechanics con print_vtp=true para UNA carpeta
% de resultados (variable `subject_folder`, p. ej. 'HOLOA_008_mirror').
%
% Lee modelo, ventana temporal y basename de inputs/<carpeta>/joint_mechanics_settings.xml
% (rutas relativas resueltas desde matlab_scripts/, como hace el pipeline), respalda el
% ForceReporter existente en joint_mechanics_backup_no_vtp/ y llama a run_joint_mechanics.
%
% Las comprobaciones y la limpieza posteriores NO se hacen aqui: tras el JM, el finalizer
% de Java crashea al destruir JointMechanicsTool (osimJAM, delete_JointMechanicsTool) y
% mata el proceso con exit 3 aunque los resultados esten completos. Las hace
% validation/postprocess_jm_vtp.py, que decide exito por el contenido de los archivos.
%
% Uso: matlab -batch "subject_folder='HOLOA_002'; run('D:\...\validation\run_jm_vtp_one.m')"

assert(exist('subject_folder', 'var') == 1, 'Define subject_folder antes de ejecutar');

comak_root = 'D:\mayra\Descargas\UPF_COMAK\COMAK';
matlab_scripts_dir = fullfile(comak_root, 'matlab_scripts');
addpath(matlab_scripts_dir);
cd(matlab_scripts_dir);   % run_joint_mechanics usa '../inputs/...' relativo al cwd

folder  = subject_folder;
res_dir = fullfile(comak_root, 'results', folder);
jm_dir  = fullfile(res_dir, 'joint_mechanics');
bak_dir = fullfile(res_dir, 'joint_mechanics_backup_no_vtp');

xml = fileread(fullfile(comak_root, 'inputs', folder, 'joint_mechanics_settings.xml'));
model_file = resolve_path(tok(xml, '<model_file>([^<]+)</model_file>'), matlab_scripts_dir);
basename   = tok(xml, '<results_file_basename>([^<]+)</results_file_basename>');
t0 = str2double(tok(xml, '<start_time>([0-9.eE+-]+)</start_time>'));
t1 = str2double(tok(xml, '<stop_time>([0-9.eE+-]+)</stop_time>'));
parts = regexp(folder, '^(HOLOA|STRATO)_(.+)$', 'tokens', 'once');
assert(~isempty(parts), 'Nombre de carpeta no reconocido: %s', folder);
project_id = parts{1};
numeric_id = parts{2};              % p. ej. '008_mirror' (se pasa literal)
comak_dir  = fullfile(res_dir, 'comak');
assert(isfile(model_file), 'Modelo no encontrado: %s', model_file);
assert(isfile(fullfile(comak_dir, [basename '_states.sto'])), 'States no encontrado');
assert(~isnan(t0) && ~isnan(t1) && t1 > t0, 'Ventana temporal invalida: %g-%g', t0, t1);

forces_file = fullfile(jm_dir, [basename '_ForceReporter_forces.sto']);
bak_file    = fullfile(bak_dir, [basename '_ForceReporter_forces.sto']);
assert(isfile(forces_file), 'No hay ForceReporter previo para respaldar: %s', forces_file);
if ~isfolder(bak_dir), mkdir(bak_dir); end
if isfile(bak_file)
    fprintf('Respaldo ya existente, no se sobrescribe: %s\n', bak_file);
else
    copyfile(forces_file, bak_file);
end

fprintf('RUN_JM_VTP_ONE %s | model=%s | t=[%g, %g]\n', folder, model_file, t0, t1);
run_joint_mechanics(model_file, comak_dir, jm_dir, numeric_id, project_id, basename, t0, t1, true);
fprintf('RUN_JM_VTP_ONE_DONE %s\n', folder);

function s = tok(xml, pattern)
    t = regexp(xml, pattern, 'tokens', 'once');
    assert(~isempty(t), 'No se encontro %s en el XML', pattern);
    s = strtrim(t{1});
end

function p = resolve_path(p, base)
    if isempty(regexp(p, '^([A-Za-z]:|[\\/])', 'once'))
        p = fullfile(base, p);
    end
    p = strrep(p, '/', filesep);
end
