# Copia parametrizada para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\step5_parallel.py; cambios: PLUGIN (linea 27 original, ruta D:\...osimJAMPlugin.dll) se lee de la variable de entorno JAM_PLUGIN (ruta al .so) con error claro si falta; ejemplo del docstring con barras normales; el resto es identico al original.
"""Step 5 (muscle-ligament path optimisation), one subprocess per wrap surface.

Functions, wrapDict, bounds and PSO settings are copied from
muscleLigamentPathOptimisationorg.py. Differences: one process per wrap,
seeded RNG, sorted() ligament iteration, absolute additional_files path,
all outputs inside --out-dir.

Example (comak43 env, from W):
    python -u step5_parallel.py --model HOLOA_002/model_HOLOA_002_ali_personalized_bcpd.osim
        --ref HOLOA_002/generic_right_updMuscPaths.osim --out-dir step5_par_seed0 --seed 0
Requires the environment variable JAM_PLUGIN (path to the osimJAMPlugin .so).
"""
import os
import sys

os.environ['OMP_NUM_THREADS'] = '1'   # before numpy / opensim are imported
sys.dont_write_bytecode = True

import argparse
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

SCRIPT_PATH = os.path.abspath(__file__)
SCRIPT_DIR = os.path.dirname(SCRIPT_PATH)
PLUGIN = os.environ.get('JAM_PLUGIN')
if not PLUGIN:
    sys.exit('ERROR: environment variable JAM_PLUGIN is not set (path to osimJAMPlugin .so). See env.sh.example')

# Define the side l or r
side = 'r'

# defien a dictionary for
if side =='r':

     wrapDict = {'Med_Lig_r':{'MCLd1','MCLd2','MCLd3','MCLd4','MCLd5', 'MCLs1','MCLs2','MCLs3','MCLs4','MCLs5','MCLs6'},
     'PatTen_r' : {'PT1', 'PT2', 'PT3', 'PT4', 'PT5','PT6'} ,
     'Med_LigP_r' : {'MCLp1' ,'MCLp2','MCLp3', 'MCLp4', 'MCLp5'},
     'Capsule_r':{'pCAP1', 'pCAP2', 'pCAP3', 'pCAP4', 'pCAP5', 'pCAP6', 'pCAP7', 'pCAP8'}
     ,'Gastroc_at_Condyles_r':{'gaslat_r','gasmed_r'},
     'GR_at_condyles_r' : {'grac_r'} ,
     'KnExt_at_fem_r' : {'recfem_r' ,'vaslat_r','vasmed_r'},
     'KnExt_vasint_at_fem_r':{'vasint_r'}
     }

else:
    wrapDict = {'Med_Lig_l':{'MCLd1','MCLd2','MCLd3','MCLd4','MCLd5', 'MCLs1','MCLs2','MCLs3','MCLs4','MCLs5','MCLs6'},
    'PatTen_l' : {'PT1', 'PT2', 'PT3', 'PT4', 'PT5','PT6'} ,
    'Med_LigP_l' : {'MCLp1' ,'MCLp2','MCLp3', 'MCLp4', 'MCLp5'},
    'Capsule_l':{'pCAP1', 'pCAP2', 'pCAP3', 'pCAP4', 'pCAP5', 'pCAP6', 'pCAP7', 'pCAP8'}
    ,'Gastroc_at_Condyles_l':{'gaslat_l','gasmed_l'},
    'GR_at_condyles_l' : {'grac_l'} ,
    'KnExt_at_fem_l' : {'recfem_l' ,'vaslat_l','vasmed_l'},
    'KnExt_vasint_at_fem_l':{'vasint_l'}
    }

# same order as the original script; the position is the fixed seed offset
WRAP_ORDER = list(wrapDict)


def load_libs():
    """Imports in the order of the original. OpenSim writes opensim.log in the cwd,
    so call this only after chdir to an output folder."""
    global osimTools, osm, ligInfo, misc, pso, comakTools
    from osimProcessing import osimTools
    import opensim as osm
    from ligamentWrappings import ligInfo
    from ligamentWrappings import misc
    from pyswarm import pso
    from opensim import LoadOpenSimLibraryExact
    LoadOpenSimLibraryExact(PLUGIN)
    from osimProcessing import comakTools


def getLigLengthROM(osimModel, ligName,  refDof, funcSet):
    lens = list()
    osmState = osimModel.initSystem()

    for tempDeg in range(-5, 106):
        # Set the knee flexion
        osimModel.getCoordinateSet().get(refDof).setValue(osmState, np.deg2rad(tempDeg))
        osmState = osimModel.updWorkingState()
        # Set the remaining DOFs

        for di in range(0, funcSet.getSize()):
            temFun = osm.SimmSpline.safeDownCast(funcSet.get(di))
            temFunName = str(temFun.getName())
            temCoordName = temFunName.split('/')[-1]

            osimModel.getCoordinateSet().get(temCoordName).setValue(osmState, temFun.calcValue(osm.Vector(1, np.deg2rad(tempDeg))))

            osmState = osimModel.updWorkingState()

        lens.append(osimTools.getForceCurrentLength(osimModel, osmState, str(ligName)))

    return lens

# we are really only intersted in (1) Smoothness and (2) similarity
def nNumDeriv(array, ordMag, y):
    # this code determines the number of derivates required
    # for the derivatve to be 0 and therefore smooth

    ################################################################################
    # Check the order of magnitude to set the threshold
    ################################################################################
    inThresh = '0.'

    for x in np.array(range(0, int(ordMag))):
        inThresh = inThresh + '0'

    if y > 9:
        posThresh = float(inThresh + str(y))  # This is sricter than the findDiscon
    else:
        posThresh = float(inThresh + '0' + str(y))

    meanVal = 10
    maxVal = 10
    rangeVal = 10
    minVal = 10
    # array
    n = 0

    while rangeVal > posThresh and maxVal > posThresh:
        deriv = np.gradient(array)

        #meanVal, minVal, maxVal, rangeVal = misc.calcDescript(deriv)
        _, _, maxVal, rangeVal = misc.calcDescript(deriv)
        #meanVal = abs(meanVal)
        maxVal = abs(maxVal)
        #minVal = abs(minVal)
        rangeVal = abs(rangeVal)
        n = n + 1
        array = deriv

    return float(n)

def calcGradientError(target, test):
    tarGrad = np.gradient(target, 0.001)
    testGrad = np.gradient(test, 0.001)


    # # calculate the RMS
    numVals = range(0, np.size(tarGrad))
    #normErr = np.zeros((1, np.size(tarGrad)))
    err = np.zeros((1, np.size(tarGrad)))

    for xi in numVals:
        # add some checks if gradient is the same
        if tarGrad[xi] < 0 and testGrad[xi] < 0: # both neagtive gradient
            err[0, xi] = abs(abs(tarGrad[xi]) - abs(testGrad[xi]))

        elif tarGrad[xi] > 0 and testGrad[xi] > 0: # both positive gradient
            err[0, xi] = abs(abs(tarGrad[xi]) - abs(testGrad[xi]))

        else: # means gradietns are different in sign.
            err[0, xi] = abs(abs(tarGrad[xi]) - abs(testGrad[xi]))
            err[0, xi] = err[0, xi] + 5

    simularity = np.mean(err) + np.max(err)

    return float(simularity)

def scaleWrapSurf(sf, unScaleModel, bod,wrapName):

    # define the model state
    scaledModel =unScaleModel.clone()
    modState= scaledModel.initSystem()

    # create a scale set and scale
    ss = osm.ScaleSet()

    # create scale
    s = osm.Scale()
    s.setSegmentName(bod)
    s.setApply(True)
    s.setScaleFactors(osm.Vec3(sf,sf,sf))
    # add to scaleSet
    ss.cloneAndAppend(s)

    # actually sclae this bad boy
    try:
        osm.WrapEllipsoid.safeDownCast(scaledModel.getBodySet().get(bod).getWrapObjectSet().get(wrapName)).extendScale(modState, ss)
    except:
        osm.WrapCylinder.safeDownCast(scaledModel.getBodySet().get(bod).getWrapObjectSet().get(wrapName)).extendScale(modState, ss)

    scaledModel.upd_BodySet()
    scaledModel.upd_ComponentSet()
    scaledModel.updWorkingState()

    return scaledModel

def editLigWraps(vals, inModel, bod, wrapName):

    # make a copy
    unEdModel = inModel.clone()
    # Vals 0 = scale
    edtModel = scaleWrapSurf(vals[0], unEdModel, bod, wrapName)

    # Vals 1 - 3 = trans
    newLoc = osm.Vec3(vals[1], vals[2], vals[3])
    edtModel.getBodySet().get(bod).getWrapObjectSet().get(wrapName).set_translation(newLoc)

    # vals 4 - 5 = rot
    newRot = osm.Vec3(vals[4], vals[5], vals[6])
    edtModel.getBodySet().get(bod).getWrapObjectSet().get(wrapName).set_xyz_body_rotation(newRot)

    edtModel.upd_BodySet()
    edtModel.upd_ComponentSet()

    return edtModel

def bodyOfWrap(wi):

    if wi == 'Capsule_' + side or wi == 'Gastroc_at_Condyles_' + side or wi == 'KnExt_at_fem_' + side or wi == 'KnExt_vasint_at_fem_' + side:
        # Call the object
        return 'femur_distal_' + side
    elif wi == 'PatTen_' + side:
        # Call the object
        return 'patella_' + side
    else:
        # Call the object
        return 'tibia_proximal_' + side

def updModelWithOptimVals(unOptModel, optimWrapsDict):

    # copy model
    optimisedModel = unOptModel

    for wi in optimWrapsDict.keys():

        optimisedModel = editLigWraps(optimWrapsDict[wi]['optVal'] , optimisedModel, bodyOfWrap(wi) , wi )  # inside the loop: apply every wrap

    return optimisedModel

def objectiveFunc(vals):

    # wrapSurf = NAME of wrapping surf being optim
    # ssModel = model being optimised
    # list of ligs being "altered" = wrapDict[wrapSurf]
    # boi = body of interest
    # refLigLens = dictionary of lengths
    # wrapDict = link wrap surf to lig

    # update the model
    updModel=editLigWraps(vals, ssModel, boi,  wrapSurf)

    # will need to be looped for every ligament
    gradError = list()
    for tLig in sorted(wrapDict[wrapSurf]):

        # get the new ligament lengths
        # reference and  test
        tarLens = refLenDict[tLig]
        testLens = getLigLengthROM(updModel, tLig, rdof, fs) # convert from m to cm

        # current wrap =
        # calcualte the gradient
        tGradError = calcGradientError(tarLens, testLens)
        gradError.append(tGradError)

    # remove smoothError - can we add the max gradError
    weightVal = np.mean(gradError)

    return weightVal


def load_models(refModelDir, ssModelDir):
    """Load reference and subject models and the secondary coordinate splines."""
    global refModel, refState, ssModel, ssState, fs, rdof

    refModel = comakTools.loadCOMAKModel(refModelDir)
    refState = refModel.initSystem()

    ssModel = comakTools.loadCOMAKModel(ssModelDir)
    ssState = ssModel.initSystem()

    if side == 'r':
        fs = osm.FunctionSet(os.path.join(SCRIPT_DIR, 'additional_files', 'secondary_coordinate_constraint_functions_r.xml'))
        rdof = 'knee_flex_r'
    else:
        fs = osm.FunctionSet(os.path.join(SCRIPT_DIR, 'additional_files', 'secondary_coordinate_constraint_functions_l.xml'))
        rdof = 'knee_flex_l'


def setup_wrap(wrapName):
    """Set the globals used by objectiveFunc and return the PSO bounds (lb, ub)."""
    global wrapSurf, boi, refLenDict

    wrapSurf = wrapName
    boi = bodyOfWrap(wrapSurf)
    wrapObject = ssModel.getBodySet().get(boi).getWrapObjectSet().get(wrapSurf)

    # Had to make a simple vers to only use trans and rot
    wrapObjInfo = ligInfo.getWrapObjectInfoSimple(wrapObject)

    # create the bounds

    # scale factors
    b0 = [0.9, 1.1]

    # translational bounds
    initTrans = wrapObjInfo['translation']

    initRot = wrapObjInfo['xyz_body_rotation']

    minTransX = initTrans[0] - 0.03
    maxTransX = initTrans[0] + 0.03
    minTransY = initTrans[1] - 0.03
    maxTransY = initTrans[1] + 0.03
    minTransZ = initTrans[2] - 0.03
    maxTransZ = initTrans[2] + 0.03


    minRotX = initRot[0] - 0.05
    maxRotX = initRot[0] + 0.05
    minRotY = initRot[1] - 0.05
    maxRotY = initRot[1] + 0.05
    minRotZ = initRot[2] - 0.05
    maxRotZ = initRot[2] + 0.05

    b1 = (minTransX, maxTransX)
    b2 = (minTransY, maxTransY)
    b3 = (minTransZ, maxTransZ)

    b4 = (minRotX, maxRotX)
    b5 = (minRotY, maxRotY)
    b6 = (minRotZ, maxRotZ)

    bndsT = [b0, b1, b2, b3, b4, b5, b6]

    lb = []
    ub = []

    for x in bndsT:
        lb.append(x[0])
        ub.append(x[1])

    refLenDict={}
    for ws in sorted(wrapDict[wrapSurf]):
        refLenstmp = getLigLengthROM(refModel, ws, rdof, fs )
        refLenDict[ws] = refLenstmp

    return lb, ub


def run_worker(args):
    """Optimise one wrap surface. cwd is this wrap's own folder."""
    wrapName = args.worker
    start = time.time()

    load_libs()
    load_models(args.ref, args.model)
    lb, ub = setup_wrap(wrapName)

    nEval = [0]

    def countedObjective(vals):
        nEval[0] += 1
        return objectiveFunc(vals)

    seed = args.seed + WRAP_ORDER.index(wrapName)
    print('Wrap {} seed {}'.format(wrapName, seed))
    np.random.seed(seed)
    optVal, fopt = pso(
    countedObjective, lb, ub,
    swarmsize=args.swarmsize,
    maxiter=args.maxiter,
    omega=0.7,
    phip=1.8,
    phig=1.8,
    minfunc=1e-4,
    minstep=1e-5,
    debug=True
    )

    # one swarm evaluation at initialisation, then one per iteration
    iterations = nEval[0] // args.swarmsize - 1
    elapsed = time.time() - start

    result = {'wrap': wrapName, 'optVal': optVal, 'fopt': float(fopt),
              'iterations': iterations, 'time_s': elapsed, 'seed': seed,
              'swarmsize': args.swarmsize, 'maxiter': args.maxiter}
    np.save(wrapName + '.npy', result)
    print('fopt {!r} iterations {} time {:.1f} s'.format(float(fopt), iterations, elapsed))


def launch_wrap(args, wrapName):
    wrapDir = os.path.join(args.out_dir, wrapName)
    os.makedirs(wrapDir)
    cmd = [sys.executable, '-u', SCRIPT_PATH,
           '--worker', wrapName,
           '--model', args.model,
           '--ref', args.ref,
           '--out-dir', wrapDir,
           '--seed', str(args.seed),
           '--swarmsize', str(args.swarmsize),
           '--maxiter', str(args.maxiter)]
    env = dict(os.environ, OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    print('Start ' + wrapName, flush=True)
    with open(os.path.join(wrapDir, wrapName + '.log'), 'w') as log:
        code = subprocess.call(cmd, cwd=wrapDir, env=env, stdout=log, stderr=subprocess.STDOUT)
    ok = code == 0 and os.path.isfile(os.path.join(wrapDir, wrapName + '.npy'))
    print('End {} exit {} {}'.format(wrapName, code, 'OK' if ok else 'FAILED'), flush=True)
    return ok


def merge(args):
    """Apply the 8 optimised wraps to a clean load of the model."""
    optimVals = dict()
    for wi in WRAP_ORDER:
        res = np.load(os.path.join(args.out_dir, wi, wi + '.npy'), allow_pickle=True).item()
        optimVals[wi] = res

    os.chdir(args.out_dir)
    load_libs()

    optimisedModel = comakTools.loadCOMAKModel(args.model)
    for wi in optimVals.keys():
        optimisedModel = editLigWraps(optimVals[wi]['optVal'], optimisedModel, bodyOfWrap(wi), wi)  # inside the loop: apply every wrap

    stem = os.path.splitext(os.path.basename(args.model))[0]
    outModel = os.path.join(args.out_dir, stem + '_optimWraps.osim')
    optimisedModel.printToXML(outModel)
    np.save(os.path.join(args.out_dir, stem + '_optimisedParameters.npy'), optimVals)
    print('Optimised model saved: ' + outModel)


def main():
    parser = argparse.ArgumentParser(description='Parallel step 5 wrap optimisation')
    parser.add_argument('--model', required=True)
    parser.add_argument('--ref', required=True)
    parser.add_argument('--out-dir', required=True)
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--swarmsize', type=int, default=50)
    parser.add_argument('--maxiter', type=int, default=120)
    parser.add_argument('--wraps', nargs='+', choices=WRAP_ORDER, default=WRAP_ORDER)
    parser.add_argument('--serial', action='store_true')
    parser.add_argument('--worker', choices=WRAP_ORDER, help=argparse.SUPPRESS)
    args = parser.parse_args()

    # forward slashes, as in the original paths
    args.model = os.path.abspath(args.model).replace('\\', '/')
    args.ref = os.path.abspath(args.ref).replace('\\', '/')
    args.out_dir = os.path.abspath(args.out_dir)

    if args.worker:
        run_worker(args)
        return

    for path in (args.model, args.ref):
        if not os.path.isfile(path):
            sys.exit('File not found: ' + path)
    if os.path.exists(args.out_dir):
        sys.exit('--out-dir already exists: ' + args.out_dir)
    if args.workers < 1:
        sys.exit('--workers must be >= 1')
    os.makedirs(args.out_dir)

    wraps = [w for w in WRAP_ORDER if w in args.wraps]
    nWorkers = 1 if args.serial else args.workers
    start = time.time()
    with ThreadPoolExecutor(max_workers=nWorkers) as pool:
        results = list(pool.map(lambda w: launch_wrap(args, w), wraps))

    failed = [w for w, ok in zip(wraps, results) if not ok]
    print('Wraps finished in {:.1f} s'.format(time.time() - start))
    if failed:
        sys.exit('Failed wraps (no merge): ' + ', '.join(failed))

    if len(wraps) == len(WRAP_ORDER):
        merge(args)
    else:
        print('Only {} of {} wraps requested: no merge'.format(len(wraps), len(WRAP_ORDER)))


if __name__ == '__main__':
    main()
