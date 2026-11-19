% RUN_HOLOA_034_SCALE - Corre ScaleTool para HOLOA_034 (sujeto directo,
% side='r', sin espejo: OA derecha + datos reales de la derecha, igual que
% HOLOA_002/033/037). Scale_Setup_HOLOA_034.xml generado desde el template
% de HOLOA_002 (mismo lado), sustituyendo solo mass y las rutas de sujeto
% (ver diff en la sesion: unicos 5 campos distintos).

comak_root = 'D:/mayra/Descargas/UPF_COMAK/COMAK';
matlab_scripts_dir = [comak_root '/matlab_scripts'];
addpath(matlab_scripts_dir);
cd(matlab_scripts_dir);

setup_file = [comak_root '/data/HOLOA_034/model/Scale_Setup_HOLOA_034.xml'];
assert(isfile(setup_file), 'No existe %s', setup_file);

import org.opensim.modeling.*
Logger.setLevelString('Debug');

fprintf('\n=== RUN_HOLOA_034_SCALE  %s ===\n', datestr(now));
scaleTool = ScaleTool(setup_file);
scaleTool.run();
fprintf('SCALE DONE\n');

scaled = [comak_root '/data/HOLOA_034/model/model_HOLOA_034_scaled.osim'];
final  = [comak_root '/data/HOLOA_034/model/model_HOLOA_034.osim'];
assert(isfile(scaled), 'No se genero %s', scaled);
assert(isfile(final),  'No se genero %s', final);
fprintf('Modelos generados OK:\n  %s\n  %s\n', scaled, final);
fprintf('\n=== RUN_HOLOA_034_SCALE finalizado %s ===\n', datestr(now));
