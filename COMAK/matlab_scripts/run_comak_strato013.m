cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_comak('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_013\model\model_STRATO_013.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_013\walking\external_loads.xml', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_013\comak', '013', 'STRATO', 'walking_013', 5.272, 6.008, 100, false, [], 0, [], 'r');
disp('COMAK FINALIZADO STRATO_013');
