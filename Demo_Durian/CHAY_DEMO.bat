@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Durian ML Demo Launcher

set "PROJECT_DIR=D:\NguyenBaoChau_DurianSoundAI"
if not exist "%PROJECT_DIR%" if exist "D:\Hue" set "PROJECT_DIR=D:\Hue"
set "PORT=8765"
set "URL=http://127.0.0.1:%PORT%"
set "PY314=C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe"
set "OPENSPEC_EXE=openspec"
if exist "C:\Users\chau1\AppData\Roaming\npm\openspec.cmd" set "OPENSPEC_EXE=C:\Users\chau1\AppData\Roaming\npm\openspec.cmd"

if exist "%PY314%" (
    set "PYTHON_EXE=%PY314%"
) else (
    set "PYTHON_EXE=python"
)

if not exist "%PROJECT_DIR%" (
    color 0C
    echo.
    echo [ERROR] Project folder not found:
    echo         %PROJECT_DIR%
    echo.
    pause
    exit /b 1
)

cd /d "%PROJECT_DIR%"

:MENU
cls
color 0B
echo ================================================================
echo                  DURIAN ML DEMO LAUNCHER
echo ================================================================
echo Project : %PROJECT_DIR%
echo Python  : %PYTHON_EXE%
echo Web URL : %URL%
echo ------------------------------------------------
echo [1] Open local web dashboard  ^(RECOMMENDED for teacher/demo presentation^)
echo [2] Check environment, syntax, OpenSpec
echo [3] Train QUICK on CPU       ^(--train-profile quick_cpu --models rf,xgb^)
echo [4] Train QUICK with GPU     ^(--train-profile quick_gpu --models rf,xgb^)
echo [5] Train FULL on CPU        ^(--train-profile full_cpu --models rf,svm,xgb^)
echo [6] Train FULL with GPU      ^(--train-profile full_gpu --models rf,svm,xgb^)
echo [7] Export run history report
echo [8] Open journal, reports, models, run history
echo [9] Explain these options
echo [0] Exit
echo ------------------------------------------------
echo QUICK = exploration/demo only, not final report evidence.
echo FULL  = candidate for report-grade if audit trail is complete.
echo GPU   = only XGBoost uses GPU; RF/SVM still use CPU.
echo TIP   = Use [1] Web dashboard for the most visual teacher/demo workflow.
echo.
set /p "CHOICE=Choose an option [0-9]: "

if "%CHOICE%"=="1" goto DASHBOARD
if "%CHOICE%"=="2" goto CHECK_ENV
if "%CHOICE%"=="3" goto TRAIN_QUICK_CPU
if "%CHOICE%"=="4" goto TRAIN_QUICK_GPU
if "%CHOICE%"=="5" goto TRAIN_FULL_CPU
if "%CHOICE%"=="6" goto TRAIN_FULL_GPU
if "%CHOICE%"=="7" goto EXPORT_REPORT
if "%CHOICE%"=="8" goto OPEN_OUTPUTS
if "%CHOICE%"=="9" goto INFO
if "%CHOICE%"=="0" goto END

echo.
echo Invalid option. Please choose 0-9.
pause
goto MENU

:TRAIN_QUICK_CPU
call :RUN_TRAIN "quick_cpu" "rf,xgb" "launcher-quick-cpu" "QUICK CPU training: Random Forest + XGBoost"
goto MENU

:TRAIN_QUICK_GPU
call :RUN_TRAIN "quick_gpu" "rf,xgb" "launcher-quick-gpu" "QUICK GPU training: Random Forest + XGBoost"
goto MENU

:TRAIN_FULL_CPU
call :RUN_TRAIN "full_cpu" "rf,svm,xgb" "launcher-full-cpu" "FULL CPU training: RF + SVM + XGBoost"
goto MENU

:TRAIN_FULL_GPU
call :RUN_TRAIN "full_gpu" "rf,svm,xgb" "launcher-full-gpu" "FULL GPU training: RF + SVM + XGBoost"
goto MENU

:DASHBOARD
cls
color 0A
echo ================================================================
echo OPEN LOCAL WEB DASHBOARD
echo ================================================================
echo URL: %URL%
echo.
echo The dashboard is for local demo and audit trail review:
echo - run quick/full from a browser;
echo - inspect run history, filters, warnings, and summaries;
echo - explain that quick runs are not final report-grade evidence.
echo - automatically generate/open Phase 2 comparison reports after training.
echo.

netstat -ano | findstr /R /C:":%PORT% .*LISTENING" >nul 2>nul
if errorlevel 1 (
    echo Starting local demo server in a new terminal...
    start "Durian Demo Server" /D "%PROJECT_DIR%" cmd /k ""%PYTHON_EXE%" "tools\local_demo_app.py" --port %PORT%"
    timeout /t 2 /nobreak >nul
) else (
    echo A server already appears to be listening on port %PORT%.
)

echo Opening browser...
start "" "%URL%"
echo.
echo If the browser is blank, wait 5-10 seconds and refresh.
pause
goto MENU

:CHECK_ENV
cls
color 0E
echo ================================================================
echo CHECK ENVIRONMENT
echo ================================================================
echo Project directory:
cd
echo.
echo Python executable:
echo %PYTHON_EXE%
echo.
echo Python version:
"%PYTHON_EXE%" --version
echo.
echo Key Python packages:
"%PYTHON_EXE%" -c "import sys; import sklearn; import xgboost; print('python_exe =', sys.executable); print('scikit-learn =', sklearn.__version__); print('xgboost =', xgboost.__version__)"
echo.
echo GPU check:
where nvidia-smi >nul 2>nul
if errorlevel 1 (
    echo nvidia-smi not found. GPU training may not be available from this shell.
) else (
    nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
)
echo.
echo Python syntax validation ^(ast.parse, no __pycache__ writes^):
"%PYTHON_EXE%" -c "import pathlib; files=[p for root in ('src','tools','experiments') if pathlib.Path(root).exists() for p in pathlib.Path(root).rglob('*.py')]; [compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec') for p in files]; print('Checked', len(files), 'Python files')"
if errorlevel 1 (
    color 0C
    echo [FAIL] Syntax validation found an error.
) else (
    color 0A
    echo [OK] Syntax validation passed.
)
echo.
echo OpenSpec validation:
"%OPENSPEC_EXE%" validate --changes review-model-and-demo-readiness
if errorlevel 1 (
    color 0E
    echo [WARN] OpenSpec validation failed or openspec is not available in this shell.
) else (
    color 0A
    echo [OK] OpenSpec validation passed.
)
echo.
if exist "tools\inventory_large_artifacts.py" (
    echo Refreshing large artifact catalog:
    "%PYTHON_EXE%" "tools\inventory_large_artifacts.py" --root "%PROJECT_DIR%"
)
echo.
pause
goto MENU

:RUN_TRAIN
set "TRAIN_PROFILE=%~1"
set "TRAIN_MODELS=%~2"
set "EXPERIMENT_SLUG=%~3"
set "TRAIN_LABEL=%~4"
cls
color 0A
echo ================================================================
echo %TRAIN_LABEL%
echo ================================================================
echo Command:
echo "%PYTHON_EXE%" "src\models\train_model_advanced.py" --train-profile %TRAIN_PROFILE% --models %TRAIN_MODELS% --experiment-slug %EXPERIMENT_SLUG% --run-note "%TRAIN_LABEL% started from Desktop launcher"
echo.
echo Notes:
echo - QUICK is exploration/demo only and is not final report evidence.
echo - FULL is a report-grade candidate only when the audit trail is complete.
echo - Split is group-aware and no same group_id is allowed in both train and holdout test.
echo - SMOTE/preprocessing stay inside the pipeline to reduce leakage risk.
echo - GPU profiles affect XGBoost only. RF, SVM, preprocessing, and file loading use CPU.
echo - After successful training this launcher generates the Phase 2 comparison report.
echo.
choice /C YN /M "Start this training now"
if errorlevel 2 exit /b 0
echo.
"%PYTHON_EXE%" "src\models\train_model_advanced.py" --train-profile %TRAIN_PROFILE% --models %TRAIN_MODELS% --experiment-slug %EXPERIMENT_SLUG% --run-note "%TRAIN_LABEL% started from Desktop launcher"
set "TRAIN_EXIT=%ERRORLEVEL%"
echo.
if not "%TRAIN_EXIT%"=="0" (
    color 0C
    echo [ERROR] Training ended with an error. Check the log above.
) else (
    color 0A
    echo [OK] Training finished.
    echo.
    echo Generating Phase 2 train profile comparison report...
    "%PYTHON_EXE%" "src\evaluation\compare_train_profiles.py"
    if exist "tools\export_run_history_report.py" (
        echo.
        echo Exporting run history report...
        "%PYTHON_EXE%" "tools\export_run_history_report.py" --limit 25
    )
)
echo.
pause
exit /b %TRAIN_EXIT%

:EXPORT_REPORT
cls
color 0A
echo ================================================================
echo EXPORT RUN HISTORY AND PHASE 2 REPORTS
echo ================================================================
if not exist "tools\export_run_history_report.py" (
    color 0C
    echo [ERROR] tools\export_run_history_report.py not found.
    pause
    goto MENU
)
"%PYTHON_EXE%" "tools\export_run_history_report.py" --limit 25
if errorlevel 1 (
    color 0C
    echo [ERROR] Report export failed.
) else (
    color 0A
    echo [OK] Report exported to reports\run_history_report.md
    if exist "reports\run_history_report.md" start "" "reports\run_history_report.md"
    echo.
    echo Generating Phase 2 train profile comparison report...
    "%PYTHON_EXE%" "src\evaluation\compare_train_profiles.py"
    if errorlevel 1 (
        color 0E
        echo [WARN] Phase 2 comparison report failed.
    ) else (
        color 0A
        echo [OK] Phase 2 comparison report generated under reports\experiment_logs.
        if exist "reports\experiment_logs" start "" "reports\experiment_logs"
    )
)
echo.
pause
goto MENU

:OPEN_OUTPUTS
cls
color 0B
echo ================================================================
echo OPEN JOURNAL AND OUTPUTS
echo ================================================================
if exist ".ai-context\journal" (
    echo Opening journal folder: .ai-context\journal
    start "" ".ai-context\journal"
) else (
    echo Journal folder not found: .ai-context\journal
)

if exist "reports\experiment_logs" (
    echo Opening reports\experiment_logs
    start "" "reports\experiment_logs"
)

if exist "reports\run_history_report.md" (
    echo Opening reports\run_history_report.md
    start "" "reports\run_history_report.md"
)

if exist "reports" (
    echo Opening reports
    start "" "reports"
)

if exist "experiments\run_history" (
    echo Opening experiments\run_history
    start "" "experiments\run_history"
)

if exist "models" (
    echo Opening models
    start "" "models"
)

if exist "data\artifacts" (
    echo Opening data\artifacts
    start "" "data\artifacts"
)
echo.
pause
goto MENU

:INFO
cls
color 0F
echo ================================================================
echo WHAT EACH OPTION MEANS
echo ================================================================
echo [1] Web dashboard
echo     Local browser UI for demo and audit review. It runs at 127.0.0.1,
echo     so it does not require internet.
echo     Recommended for teacher/demo presentation because it is visual and
echo     shows run history, explanations, and Phase 2 reports.
echo.
echo [3] / [4] QUICK training
echo     Runs RF and XGBoost only with explicit profiles:
echo     quick_cpu or quick_gpu, --models rf,xgb.
echo     Use it for fast checks, comparison, and live demo. Do not present

echo     quick metrics as final report-grade evidence.
echo.
echo [5] / [6] FULL training
echo     Runs RF, SVM, and XGBoost with explicit profiles:
echo     full_cpu or full_gpu, --models rf,svm,xgb.
echo     Use it when you need a report-grade candidate. It still needs

echo     complete metadata, clean warnings, and audit trail review.
echo.
echo [7] Export run history report
echo     Writes reports\run_history_report.md from metadata/run history only.
echo     It does not read raw CSV data and includes non-report-grade warnings.
echo.
echo GPU notes
echo     GPU train profiles let XGBoost use the NVIDIA GPU.
echo     Random Forest, SVM, preprocessing, SMOTE, plots, and file loading

echo     still run on CPU. CPU and GPU work by pipeline stage, not all at once.
echo.
echo Phase 2 report
echo     After successful terminal training, this launcher runs:
echo     python src/evaluation/compare_train_profiles.py
echo     The report compares quick_cpu, quick_gpu, full_cpu, and full_gpu.
echo.
echo Leakage notes
echo     The pipeline has guardrails: feature whitelist, group-aware split,
echo     preprocessing/SMOTE inside pipeline, and holdout group-overlap checks.
echo     Say this as risk control, not as an absolute zero-leakage proof.
echo.
pause
goto MENU

:END
endlocal
exit /b 0
