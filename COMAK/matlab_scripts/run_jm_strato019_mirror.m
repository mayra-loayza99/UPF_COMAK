cd('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts');
run_joint_mechanics('D:\mayra\Descargas\UPF_COMAK\COMAK\data\STRATO_019\model\model_STRATO_019_mirror.osim', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_019_mirror\comak', 'D:\mayra\Descargas\UPF_COMAK\COMAK\results\STRATO_019_mirror\joint_mechanics', '019_mirror', 'STRATO', 'walking_019_mirror', 5.120, 6.320, false);
disp('JM_DONE_STRATO_019_mirror');
