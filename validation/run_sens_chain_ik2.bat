@echo off
rem Uso: run_sens_chain_ik2.bat <V> <integrador_IK> <ik_accuracy>
rem IK con esos parametros (settle 1e-4 y barrido 100 como produccion) y luego COMAK+JM con contact_energy 0, settle 1e-4/1e-6 y pesos.
set "V=%~1"
set "ROOT=D:/mayra/Descargas/UPF_COMAK"
set "MODEL=%ROOT%/COMAK/data/HOLOA_002/model/model_HOLOA_002.osim"
set "TRC=%ROOT%/COMAK/data/HOLOA_002/walking/W11_HOLOA_ID_002.trc"
matlab -batch "cd('%ROOT%/COMAK/matlab_scripts'); sens_run_ik('%MODEL%','%TRC%','../results/HOLOA_002_sens%V%/comak_inverse_kinematics','002_sens%V%','HOLOA','walking_002',7.01,8.208,'r',%~2,%~3,100)" > "%ROOT%/logs/sens_%V%_ik.log" 2>&1
if errorlevel 1 ( echo FALLO IK %V% & exit /b 1 )
call "%ROOT%/validation/run_sens_variant.bat" %V% 0 1e-4 1e-6 true
exit /b %ERRORLEVEL%
