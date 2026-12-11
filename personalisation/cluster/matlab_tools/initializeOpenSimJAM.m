% Copia parametrizada para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\matlab_tools\initializeOpenSimJAM.m; cambios: linea 5 original (jamRoot con ruta D:\) sustituida por getenv('JAM_ROOT'); la libreria JAM se toma de getenv('JAM_PLUGIN') si existe (en Linux, el .so) y si no de bin/osimJAM.dll como el original; binPath admite getenv('JAM_BIN') (defecto fullfile(jamRoot,'bin')); en Linux se antepone binPath a LD_LIBRARY_PATH en vez de PATH. SIN VERIFICAR en Correfoc: la estructura de carpetas del JAM Linux puede diferir.
function initializeOpenSimJAM()
% Select the complete JAM 4.3 runtime before importing OpenSim classes.
    persistent ready
    if isequal(ready,true), return; end
    jamRoot = getenv('JAM_ROOT');
    assert(~isempty(jamRoot), 'OpenSimJAM:RuntimeMissing', 'JAM_ROOT is not set (see env.sh.example)');
    jarPath = fullfile(jamRoot, 'sdk', 'Java', 'org-opensim-modeling.jar');
    binPath = getenv('JAM_BIN');
    if isempty(binPath), binPath = fullfile(jamRoot, 'bin'); end
    jamLibrary = getenv('JAM_PLUGIN');
    if isempty(jamLibrary), jamLibrary = fullfile(binPath, 'osimJAM.dll'); end
    assert(isfile(jarPath) && isfile(jamLibrary), ...
        'OpenSimJAM:RuntimeMissing', 'Complete JAM runtime not found: %s', jamRoot);

    configured = lower(replace(string(javaclasspath('-all')), '\', '/'));
    expected = lower(replace(string(jarPath), '\', '/'));
    modelingJars = configured(endsWith(configured, '/org-opensim-modeling.jar'));
    assert(isscalar(modelingJars) && modelingJars == expected, ...
        'OpenSimJAM:JavaPathMismatch', ...
        ['MATLAB must use only this JAM JAR: %s\n' ...
         'Update javaclasspath.txt and javalibrarypath.txt, then restart MATLAB.'], ...
        jarPath);

    % Set the dependency search path before any OpenSim native class loads.
    if ispc
        pathVar = 'PATH';
    else
        pathVar = 'LD_LIBRARY_PATH';
    end
    pathEntries = strsplit(getenv(pathVar), pathsep);
    pathEntries(strcmpi(pathEntries, binPath)) = [];
    setenv(pathVar, strjoin([{binPath}, pathEntries], pathsep));

    import org.opensim.modeling.*
    loaded = opensimCommon.LoadOpenSimLibraryExact(jamLibrary);
    assert(loaded, 'OpenSimJAM:LibraryLoadFailed', ...
        'Failed to load JAM library: %s', jamLibrary);
    tool = COMAKInverseKinematicsTool();
    fprintf('OpenSim-JAM ready: %s\n', char(tool.getConcreteClassName()));
    ready=true;
end
