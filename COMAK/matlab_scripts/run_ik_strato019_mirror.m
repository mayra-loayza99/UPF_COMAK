cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_ik('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_019\model\model_STRATO_019_mirror.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_019\walking\W18_STRATO_ID_019_mirror.trc', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_019_mirror\comak_inverse_kinematics', '019_mirror', 'STRATO', 'walking_019_mirror', 5.120, 6.320, 'r');
disp('IK_DONE_STRATO_019_mirror');
