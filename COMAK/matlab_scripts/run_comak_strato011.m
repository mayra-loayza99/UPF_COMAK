cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_011\model\model_STRATO_011.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_011\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_011\comak', '011', 'STRATO', 'walking_011', 5.942, 7.392, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_011');
