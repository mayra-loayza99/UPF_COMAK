% RUN_HOLOA_114_MIRROR_PARAVIEW - Genera las animaciones 3D reales de Paraview
% (side/top, .pvsm, screenshots, mp4, gif) para HOLOA_114_mirror, usando
% los .vtp ya generados en results/HOLOA_114_mirror/joint_mechanics/.
% Mismo patron que STRATO_001_mirror y HOLOA_094 (ver logs/paraview_*.log).

comak_root = 'D:/mayra/Descargas/UPF_COMAK/COMAK';
matlab_scripts_dir = [comak_root '/matlab_scripts'];
addpath(matlab_scripts_dir);
cd(matlab_scripts_dir);   % runParaviewVisualization usa rutas relativas '../results/...'

vtp_check = dir([comak_root '/results/HOLOA_114_mirror/joint_mechanics/*.vtp']);
assert(~isempty(vtp_check), 'No hay .vtp en joint_mechanics — corre Joint Mechanics con print_vtp=true primero');

fprintf('\n=== RUN_HOLOA_114_MIRROR_PARAVIEW  %s ===\n', datestr(now));
fprintf('%d archivos .vtp encontrados\n', numel(vtp_check));

runParaviewVisualization('114_mirror', 'HOLOA');

out_dir = [comak_root '/results/HOLOA_114_mirror/graphics/paraview'];
side_gif = [out_dir '/side_animation_HOLOA_114_mirror.gif'];
top_gif  = [out_dir '/top_animation_HOLOA_114_mirror.gif'];
assert(isfile(side_gif), 'No se genero %s', side_gif);
assert(isfile(top_gif), 'No se genero %s', top_gif);

fprintf('\n Paraview OK: %s\n', out_dir);
fprintf('\n=== RUN_HOLOA_114_MIRROR_PARAVIEW finalizado %s ===\n', datestr(now));
