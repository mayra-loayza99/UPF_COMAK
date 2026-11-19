cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_ik('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_018\model\model_STRATO_018_mirror.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_018\walking\W5_STRATO_ID_018_mirror.trc', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_018_mirror\comak_inverse_kinematics', '018_mirror', 'STRATO', 'walking_018_mirror', 5.136, 6.048, 'r');
disp('IK_DONE_STRATO_018_mirror');
