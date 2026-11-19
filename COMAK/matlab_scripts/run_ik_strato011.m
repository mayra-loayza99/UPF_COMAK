cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_ik('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_011\model\model_STRATO_011.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_011\walking\W2_STRATO_ID_011.trc', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_011\comak_inverse_kinematics', '011', 'STRATO', 'walking_011', 5.942, 7.392, 'r');
disp('IK_DONE_STRATO_011');
