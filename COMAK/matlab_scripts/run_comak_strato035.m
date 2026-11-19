cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_035\model\model_STRATO_035.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_035\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_035\comak', '035', 'STRATO', 'walking_035', 5.298, 6.496, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_035');
