cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_012\model\model_STRATO_012_mirror.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_012\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_012_mirror\comak', '012_mirror', 'STRATO', 'walking_012_mirror', 6.166, 7.260, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_012_mirror');
