cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_ik('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_035\model\model_STRATO_035.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_035\walking\W8_STRATO_ID_035.trc', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_035\comak_inverse_kinematics', '035', 'STRATO', 'walking_035', 5.298, 6.496, 'r');
disp('IK_DONE_STRATO_035');
