@echo off
rem Uso: run_sens_variant2.bat <V> <contact_energy> <settle_threshold> <settle_accuracy> <pesos true|false> <modelo orig|ali>
rem Prueba de sensibilidad HOLOA_002 (ver notes/sensibilidad_holoa002_config_ali_2026-11-19.md). MATLAB normal de Mayra.
set "V=%~1"
set "ROOT=D:/mayra/Descargas/UPF_COMAK"
set "MODEL=%ROOT%/COMAK/data/HOLOA_002/model/model_HOLOA_002.osim"
if "%~6"=="ali" set "MODEL=%ROOT%/COMAK/data/HOLOA_002/model/model_HOLOA_002_sensV3.osim"
set "EXT=%ROOT%/COMAK/data/HOLOA_002/walking/external_loads.xml"
matlab -batch "cd('%ROOT%/COMAK/matlab_scripts'); sens_run_comak('%MODEL%','%EXT%','../results/HOLOA_002_sens%V%/comak','002_sens%V%','HOLOA','walking_002',%~2,%~3,%~4,%~5,'r')" > "%ROOT%/logs/sens_%V%_comak.log" 2>&1
if errorlevel 1 ( echo FALLO COMAK %V% & exit /b 1 )
matlab -batch "cd('%ROOT%/COMAK/matlab_scripts'); run_joint_mechanics('%MODEL%','../results/HOLOA_002_sens%V%/comak','../results/HOLOA_002_sens%V%/joint_mechanics','002_sens%V%','HOLOA','walking_002',7.01,8.208,false)" > "%ROOT%/logs/sens_%V%_jm.log" 2>&1
echo FIN %V% (exit JM %ERRORLEVEL%)
exit /b 0
