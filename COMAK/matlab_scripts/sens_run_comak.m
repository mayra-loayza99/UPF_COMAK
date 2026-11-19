function [] = sens_run_comak(model_file, ext_load_file, comak_result_dir, numeric_id, project_id, results_basename, contact_energy_weight, settle_threshold, settle_accuracy, use_ali_weights, side)
    % SENSITIVITY version of run_comak.m: standard branch only (no MW-result
    % dir, no contact-energy comparison). Calls sens_configurar_comak_base.
    % If use_ali_weights is true, applies a custom COMAKCostFunctionParameterSet
    % (bfsh not included; glmed2 points to glmed2).

    arguments
        model_file
        ext_load_file
        comak_result_dir
        numeric_id
        project_id
        results_basename
        contact_energy_weight = 100
        settle_threshold = 1e-2
        settle_accuracy = 1e-2
        use_ali_weights = false
        side = 'r'
    end

    % LIMPIEZA INICIAL
    import org.opensim.modeling.*
    Logger.setLevelString('Debug');

    % Limpiar directorio de resultados
    limpiar_archivos_comak(comak_result_dir);

    ik_file = ['../results/' project_id '_' numeric_id ...
               '/comak_inverse_kinematics/' results_basename '_ik.mot'];

    % Leer archivo IK
    ik_data = importdata(ik_file);
    time = ik_data.data(:,1);

    if isempty(time) || any(isnan(time))
        error('El archivo IK no contiene datos de tiempo válidos.');
    end

    % Derivar tiempos
    time_start = time(1);
    time_stop = time(end);

    fprintf('=== CONFIGURACIÓN COMAK (SENS) ===\n');
    fprintf('Paciente: %s_%s\n', project_id, numeric_id);
    fprintf('Tiempo: %.3f - %.3f s\n', time_start, time_stop);
    fprintf('Contact energy weight: %.1f\n', contact_energy_weight);
    fprintf('Settle threshold: %g | Settle accuracy: %g | Ali weights: %d\n', ...
        settle_threshold, settle_accuracy, use_ali_weights);

    comak = sens_configurar_comak_base(model_file, ext_load_file, ...
        results_basename, time_start, time_stop, contact_energy_weight, ...
        comak_result_dir, results_basename, project_id, numeric_id, side, ...
        settle_threshold, settle_accuracy);

    if use_ali_weights == true
        cost_fun_param_set = configurar_muscle_weights_ali(side);
        comak.set_COMAKCostFunctionParameterSet(cost_fun_param_set);
    end

    comak.print(['../inputs/' project_id '_' numeric_id '/comak_settings.xml']);
    disp(['Running COMAK Tool (sens) with contact energy weight = ' num2str(contact_energy_weight) ' ...'])
    comak.run();

    % LIMPIEZA CRÍTICA
    clear comak
    java.lang.System.gc()
    pause(0.3)
    fprintf('COMAK (sens) completado y limpiado.\n');

    java.lang.System.gc()
    fprintf('=== COMAK FINALIZADO ===\n\n');
end

function limpiar_archivos_comak(result_dir)
    if ~exist(result_dir, 'dir')
        mkdir(result_dir);
        return;
    end

    % Eliminar archivos de resultados previos
    delete(fullfile(result_dir, '*.sto'));
    delete(fullfile(result_dir, '*.mot'));
    delete(fullfile(result_dir, '*.log'));
end

function cost_fun_param_set = configurar_muscle_weights_ali(side)
    import org.opensim.modeling.*

    sfx = ['_' side];

    cost_fun_param_set = COMAKCostFunctionParameterSet();
    cost_fun_param = COMAKCostFunctionParameter();

    musculos = {
        'bflh',    2;
        'semimem', 2;
        'semiten', 2;
        'gaslat',  7;
        'gasmed',  4;
        'recfem',  3;
        'soleus',  0.9;
        'glmed1',  0.9;
        'glmed2',  0.9;
        'glmed3',  0.9;
        'glmin1',  0.9;
        'glmin2',  0.9;
        'glmin3',  0.9;
    };

    for i = 1:size(musculos, 1)
        nombre = [musculos{i,1} sfx];
        cost_fun_param.setName(nombre);
        cost_fun_param.set_actuator(['/forceset/' nombre]);
        cost_fun_param.set_weight(Constant(musculos{i,2}));
        cost_fun_param_set.cloneAndAppend(cost_fun_param);
    end
end
