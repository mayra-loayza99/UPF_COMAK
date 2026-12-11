# Copia parametrizada para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\muscleLigamentCalibration.py; cambios: lineas 11, 13, 15 originales (rutas D:/... de HOLOA_004) sustituidas por rutas construidas con PERS_ROOT y el sujeto (sys.argv[1]); se anade un bloque inicial de lectura de argumentos y os.chdir al work (./additional_files se lee desde alli); el resto es identico al original.
# Uso: python muscleLigamentCalibration.py <SUJETO> [<modelo_ss_entrada.osim en <work>/<SUJETO>/>]
import os
import sys

if len(sys.argv) < 2:
    sys.exit('Usage: python muscleLigamentCalibration.py <SUBJECT> [input_model_file_name]')
if not os.environ.get('PERS_ROOT'):
    sys.exit('ERROR: environment variable PERS_ROOT is not set. See env.sh.example')
SUBJ = sys.argv[1]
WORK_DIR = os.path.join(os.environ['PERS_ROOT'], 'lote_prepers', SUBJ, 'work')
SUBJ_DIR = os.path.join(WORK_DIR, SUBJ)
SS_IN = sys.argv[2] if len(sys.argv) > 2 else 'model_' + SUBJ + '_ali_personalized_bcpd_fibula_optimWraps.osim'
os.chdir(WORK_DIR)   # ./additional_files is read from here

from osimProcessing import comakTools
import opensim as osim
import numpy as np

# select the side l or r
side = 'r'
# define ref coord
refCoordName = 'knee_flex_r';

#load the scaled Model
ssModel = comakTools.loadCOMAKModel(os.path.join(SUBJ_DIR, SS_IN))
# make a copy of calibration later
refModel = comakTools.loadCOMAKModel(os.path.join(SUBJ_DIR, 'generic_right_updMuscPaths.osim'))
# outputdir
ssModelOutputDir = os.path.join(SUBJ_DIR, SUBJ + '_tobecalibrated.osim')

refLigStrains = dict()
ssLigLengths = dict()

refNFL = dict()
refTS = dict()

ssFL = dict()
ssTL = dict()

ssNewLigL0 = dict()
ssOFL = dict()
ssTSL = dict()

## First Ligament

# load the spline functions
if side == 'r':
    splineFunctions = osim.FunctionSet('./additional_files/secondary_coordinate_constraint_functions_r.xml')
else:
    splineFunctions = osim.FunctionSet('./additional_files/secondary_coordinate_constraint_functions_l.xml')

# get reference values for the reference model
# loop through -5 - 120
refState = refModel.initSystem()
ssState = ssModel.initSystem()

# pre allocated into lists because bleh
for fi in range(0, refModel.getForceSet().getSize() - 1):
    if refModel.getForceSet().get(fi).getConcreteClassName() == 'Blankevoort1991Ligament':
        refLig = osim.Blankevoort1991Ligament.safeDownCast(refModel.getForceSet().get(fi))
        ssLig = osim.Blankevoort1991Ligament.safeDownCast(ssModel.getForceSet().get(refLig.getName()))
        # get the strain - add +1 for %
        refLigStrains[str(refLig.getName())]= list()
        refLigStrains[str(refLig.getName())] = list()
        # get the lengths
        ssLigLengths[str(ssLig.getName())] = list()
        ssLigLengths[str(ssLig.getName())]  = list()

        ssNewLigL0[str(ssLig.getName())]  = list()

    elif refModel.getForceSet().get(fi).getConcreteClassName() == 'Millard2012EquilibriumMuscle':
        # get muscles
        refMusc = refModel.getMuscles().get(fi)
        ssMusc = ssModel.getMuscles().get(fi)

        refNFL[str(refMusc.getName())] = list()
        refTS[str(refMusc.getName())] = list()

        ssFL[str(ssMusc.getName())] = list()
        ssTL[str(ssMusc.getName())] = list()

        ssOFL[str(ssMusc.getName())] = list()
        ssTSL[str(ssMusc.getName())] = list()


for tempDeg in range(-5,120):
    # set the model position wrt knee flexion
    refModel.getCoordinateSet().get(refCoordName).setValue(refState,np.deg2rad(tempDeg))
    ssModel.getCoordinateSet().get(refCoordName).setValue(ssState,np.deg2rad(tempDeg))

    # now deal with the secondary coordainte
    for ci in range(0,splineFunctions.getSize()-1):
        tempFunc = osim.SimmSpline.safeDownCast(splineFunctions.get(ci))
        tempFuncName = str(tempFunc.getName())
        tempFuncCoordName = tempFuncName.split('/')
        tempFuncCoordName = str(tempFuncCoordName[3])

        refModel.getCoordinateSet().get(tempFuncCoordName).setValue(refState, tempFunc.calcValue(osim.Vector(1,np.deg2rad(tempDeg))))
        ssModel.getCoordinateSet().get(tempFuncCoordName).setValue(ssState, tempFunc.calcValue(osim.Vector(1,np.deg2rad(tempDeg))))
    # once the models are posed get
    # strain in the ref model and
    # length in the ss model
    for fi in range(0,refModel.getForceSet().getSize()-1):
        if refModel.getForceSet().get(fi).getConcreteClassName() == 'Blankevoort1991Ligament':
            refLig = osim.Blankevoort1991Ligament.safeDownCast(refModel.getForceSet().get(fi))
            ssLig = osim.Blankevoort1991Ligament.safeDownCast(ssModel.getForceSet().get(refLig.getName()))
            # get the strain - add +1 for %
            refLigStrains[refLig.getName()].append(refLig.getStrain(refState) + 1)
            refLigStrains[refLig.getName()].append(refLig.getStrain(refState) + 1)
            # get the lengths
            ssLigLengths[ssLig.getName()].append(ssLig.getLength(ssState))
            ssLigLengths[ssLig.getName()].append(ssLig.getLength(ssState))

        elif refModel.getForceSet().get(fi).getConcreteClassName() == 'Millard2012EquilibriumMuscle':
            # get muscles
            refMusc = refModel.getMuscles().get(fi)
            ssMusc  = ssModel.getMuscles().get(fi)

            refNFL[refMusc.getName()].append(refMusc.getNormalizedFiberLength(refState))
            refTS[refMusc.getName()].append(refMusc.getTendonStrain(refState) + 1)

            ssFL[ssMusc.getName()].append(ssMusc.getFiberLength(ssState))
            ssTL[ssMusc.getName()].append(ssMusc.getTendonLength(ssState))

# now we have the lengths and strains calculate the required ref length at
# each points
# ssNewL0 = ssRefLen/refStrain
ligNames = refLigStrains.keys()

#ssNewLigL0=[];

for ligRef in ligNames:
    # convert to np arrays for calcs
    ssLigLengths[ligRef] = np.array((ssLigLengths[ligRef]))
    refLigStrains[ligRef] = np.array((refLigStrains[ligRef]))

    ssNewLigL0[ligRef] = ssLigLengths[ligRef]/refLigStrains[ligRef]

    #set in model
    osim.Blankevoort1991Ligament.safeDownCast(ssModel.getForceSet().get(ligRef)).set_slack_length(np.mean(ssNewLigL0[ligRef]))

    ssModel.updForceSet()

muscNames = refNFL.keys()

#ssOFL=[];
#ssTSL =[];

for muscRef in muscNames:
    # convert to np arrays for calcs
    ssFL[muscRef] = np.array((ssFL[muscRef]))
    refNFL[muscRef] = np.array((refNFL[muscRef]))
    ssTL[muscRef]  = np.array((ssTL[muscRef]))
    refTS[muscRef]  = np.array((refTS[muscRef]))

    ssOFL[muscRef] = ssFL[muscRef]/refNFL[muscRef]
    ssTSL[muscRef] = ssTL[muscRef]/refTS[muscRef]


    ssModel.getMuscles().get(muscRef).setOptimalFiberLength(np.mean(ssOFL[muscRef]))
    ssModel.getMuscles().get(muscRef).setTendonSlackLength(np.mean(ssTSL[muscRef]))

    ssModel.updMuscles()

# SAVE
ssModel.printToXML(ssModelOutputDir)
