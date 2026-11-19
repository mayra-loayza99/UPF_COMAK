cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_ik('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_014\model\model_STRATO_014.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_014\walking\W10_STRATO_ID_014.trc', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_014\comak_inverse_kinematics', '014', 'STRATO', 'walking_014', 5.080, 6.244, 'r');
disp('IK_DONE_STRATO_014');
