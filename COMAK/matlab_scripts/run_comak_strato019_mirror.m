cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_019\model\model_STRATO_019_mirror.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_019\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_019_mirror\comak', '019_mirror', 'STRATO', 'walking_019_mirror', 5.120, 6.320, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_019_mirror');
