cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_018\model\model_STRATO_018_mirror.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_018\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_018_mirror\comak', '018_mirror', 'STRATO', 'walking_018_mirror', 5.136, 6.048, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_018_mirror');
