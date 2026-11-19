cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_ik('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_036\model\model_STRATO_036.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_036\walking\W18_STRATO_ID_036.trc', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_036\comak_inverse_kinematics', '036', 'STRATO', 'walking_036', 6.218, 7.480, 'r');
disp('IK_DONE_STRATO_036');
