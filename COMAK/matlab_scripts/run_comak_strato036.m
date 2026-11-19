cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_036\model\model_STRATO_036.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_036\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_036\comak', '036', 'STRATO', 'walking_036', 6.218, 7.480, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_036');
