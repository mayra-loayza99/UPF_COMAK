% Copia parametrizada para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\muscleLigamentCalibration_fixed.m; cambios: lineas 9-11 originales (WORK_DIR, CODES_DIR, SUBJ_DIR con rutas D:\ de HOLOA_004) y nombres SS_IN/OUT_MODEL de HOLOA_004 sustituidos por getenv('PERS_ROOT') y getenv('SUBJ'); el resto es identico al original.
% Fixed copy of the lab's muscleLigamentCalibration.m (step 7). Lines marked [fix] changed.
% Edit the SETTINGS block only.
%% Setup Environment and Folders
clear;
clc;
close ;

%% SETTINGS (from environment: PERS_ROOT, SUBJ) --------------------
PERS_ROOT = getenv('PERS_ROOT');
SUBJ      = getenv('SUBJ');
assert(~isempty(PERS_ROOT), 'PERS_ROOT is not set (see env.sh.example)');
assert(~isempty(SUBJ), 'SUBJ is not set (export SUBJ=<subject> before launching MATLAB)');
WORK_DIR  = fullfile(PERS_ROOT, 'lote_prepers', SUBJ, 'work');          % contains additional_files/
CODES_DIR = fullfile(WORK_DIR, 'matlab_tools');
SUBJ_DIR  = [WORK_DIR '/' SUBJ];
SS_IN     = [SUBJ '_tobecalibrated.osim'];          % output of step 6 (Python)
REF_MODEL = 'generic_right_updMuscPaths.osim';                  % scaled model
OUT_MODEL = [SUBJ '_personalised_final.osim'];
SIDE      = 'r';                                 % 'l' or 'r'
%% -----------------------------------------------------------------


% [fix] JAM runtime instead of prepending C:\OpenSim 4.3\bin (that bin is not the
% JAM build; putting it first caused the osimJavaJNI 'procedure not found' error).
cd(WORK_DIR)   % ./additional_files is read from here
addpath(CODES_DIR)   % folder with initializeOpenSimJAM.m
initializeOpenSimJAM();
showLigPlots = false;   % true = original per-ligament figures (76 figures)

import org.opensim.modeling.*

% select the side l or r
side = SIDE;
% define ref coord
refCoordName = ['knee_flex_' side];   % [fix] was 'knee_flex_r' -> flexed the RIGHT knee for a left model

%load the scaled Model
ssModel = Model([SUBJ_DIR '/' SS_IN]);
% make a copy of calibration later
refModel = Model([SUBJ_DIR '/' REF_MODEL]);
% outputdir
ssModelOutputDir = [SUBJ_DIR '/' OUT_MODEL];

refLigStrains = [];
ssLigLengths = [];

refNFL = [];
refTS = [];

ssFL = [];
ssTL = [];

%% First Ligament

% load the spline functions
if side == 'r'
    splineFunctions = FunctionSet('./additional_files/secondary_coordinate_constraint_functions_r.xml');
else
    splineFunctions = FunctionSet('./additional_files/secondary_coordinate_constraint_functions_l.xml');
end
% get reference values for the reference model
% loop through -5 - 120
refState = refModel.initSystem();
ssState = ssModel.initSystem();

cntr = 1;
for tempDeg = -5:120

    % set the model position wrt knee flexion
    refModel.getCoordinateSet().get(refCoordName).setValue(refState,deg2rad(tempDeg))
    ssModel.getCoordinateSet().get(refCoordName).setValue(ssState,deg2rad(tempDeg))

    % now deal with the secondary coordainte
    for ci = 0:splineFunctions.getSize()-1
        tempFunc = SimmSpline.safeDownCast(splineFunctions.get(ci));
        tempFuncName = char(tempFunc.getName());
        tempFuncCoordName = strsplit(tempFuncName,'/');
        tempFuncCoordName = char(tempFuncCoordName(4));

        refModel.getCoordinateSet().get(tempFuncCoordName).setValue(refState, tempFunc.calcValue(Vector(1,deg2rad(tempDeg))))
        ssModel.getCoordinateSet().get(tempFuncCoordName).setValue(ssState, tempFunc.calcValue(Vector(1,deg2rad(tempDeg))))
    end

    % once the models are posed get
    % strain in the ref model and
    % length in the ss model

    for fi = 0:refModel.getForceSet().getSize()-1   % [fix] Java index starts at 0 (was 1: skipped the first muscle)
        fClass = char(refModel.getForceSet().get(fi).getConcreteClassName());
        if strcmp(fClass, 'Blankevoort1991Ligament')   % [fix] strcmp instead of == (strings of different length)
            refLig = Blankevoort1991Ligament.safeDownCast(refModel.getForceSet().get(fi));
            ssLig = Blankevoort1991Ligament.safeDownCast(ssModel.getForceSet().get(refLig.getName()));

            % get the strain - add +1 for %
            refLigStrains.(char(refLig.getName()))(cntr) = refLig.getStrain(refState) + 1;

            % get the lengths
            ssLigLengths.(char(ssLig.getName()))(cntr) = ssLig.getLength(ssState);


        elseif strcmp(fClass, 'Millard2012EquilibriumMuscle')

            % get muscles
            refMusc = refModel.getMuscles().get(fi);
            ssMusc  = ssModel.getMuscles().get(fi);


            refNFL.(char(refMusc.getName()))(cntr) = refMusc.getNormalizedFiberLength(refState);
            refTS.(char(refMusc.getName()))(cntr) = refMusc.getTendonStrain(refState) + 1;

            ssFL.(char(ssMusc.getName()))(cntr) = ssMusc.getFiberLength(ssState);
            ssTL.(char(ssMusc.getName()))(cntr) = ssMusc.getTendonLength(ssState);

        end

    end
    cntr=cntr+1;
end


% now we have the lengths and strains calculate the required ref length at
% each points
% ssNewL0 = ssRefLen/refStrain
ligNames = fieldnames(refLigStrains);

ssNewLigL0=[];

for ligRef = 1:length(ligNames)
    for ii =1:length(ssLigLengths.(ligNames{ligRef}))
        ssNewLigL0.(ligNames{ligRef})(ii) = ssLigLengths.(ligNames{ligRef})(ii)/refLigStrains.(ligNames{ligRef})(ii);
    end

    %set in model
    Blankevoort1991Ligament.safeDownCast(ssModel.getForceSet().get(ligNames{ligRef})).set_slack_length(mean(ssNewLigL0.(ligNames{ligRef})))

    ssModel.updForceSet()
end


%% print and plot the estimated

for ii =1:length(ligNames)*showLigPlots
    h = figure();
    subplot(1,3,1)
    tval = ssNewLigL0.(ligNames{ii});
    plot(tval, 'r-')
    hold on
    plot(63, mean(tval), 'b*')
    title(strcat(ligNames{ii}, ' new ref strains'))

    subplot(1,3,2)
    plot(refLigStrains.(ligNames{ii}), 'k')
    hold on
    title(' REF strains ' )

    subplot(1,3,3)
    tlen = ssLigLengths.(ligNames{ii})/mean(tval);
    plot(tlen)
    hold on
    title('Subject specific model strains')

    %waitfor(h)

end


muscNames = fieldnames(refNFL);

ssOFL=[];
ssTSL =[];
for muscRef = 1:length(muscNames)

    for ii = 1:length(refNFL.(muscNames{muscRef}))
        ssOFL.(muscNames{muscRef})(ii) = ssFL.(muscNames{muscRef})(ii)/refNFL.(muscNames{muscRef})(ii);
        ssTSL.(muscNames{muscRef})(ii) = ssTL.(muscNames{muscRef})(ii)/refTS.(muscNames{muscRef})(ii);
    end

    ssModel.getMuscles().get(muscNames{muscRef}).setOptimalFiberLength(mean(ssOFL.(muscNames{muscRef})));
    ssModel.getMuscles().get(muscNames{muscRef}).setTendonSlackLength(mean(ssTSL.(muscNames{muscRef})));

    ssModel.updMuscles()
end
%% SAVE
ssModel.print(ssModelOutputDir);
fprintf('Saved final calibrated model: %s\n', ssModelOutputDir);
