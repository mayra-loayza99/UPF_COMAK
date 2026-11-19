cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_014\model\model_STRATO_014.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_014\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_014\comak', '014', 'STRATO', 'walking_014', 5.080, 6.244, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_014');
