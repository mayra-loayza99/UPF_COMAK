cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_joint_mechanics('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_011\model\model_STRATO_011.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_011\comak', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_011\joint_mechanics', '011', 'STRATO', 'walking_011', 5.942, 7.392, false);
disp('JM_DONE_STRATO_011');
