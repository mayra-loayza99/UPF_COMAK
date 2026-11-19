cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_ik('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_013\model\model_STRATO_013.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_013\walking\W10_STRATO_ID_013.trc', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_013\comak_inverse_kinematics', '013', 'STRATO', 'walking_013', 5.272, 6.008, 'r');
disp('IK_DONE_STRATO_013');
