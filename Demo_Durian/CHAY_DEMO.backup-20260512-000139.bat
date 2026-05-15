@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Durian ML Demo Launcher

set "PROJECT_DIR=D:\NguyenBaoChau_DurianSoundAI"
if not exist "%PROJECT_DIR%" if exist "D:\Hue" set "PROJECT_DIR=D:\Hue"
set "PORT=8765"
set "URL=http://127.0.0.1:%PORT%"
set "PY314=C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe"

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
echo [1] Open local web dashboard
echo [2] Check environment, Python, GPU, compile
echo [3] Train FAST on CPU       ^(--models rf,xgb^)
echo [4] Train FAST with GPU     ^(XGBoost cuda only^)
echo [5] Train FULL on CPU       ^(--models rf,svm,xgb^)
echo [6] Train FULL with GPU     ^(RF/SVM CPU + XGBoost cuda^)
echo [7] Open journal, reports, models folders
echo [8] Explain these options
echo [9] Exit
echo ------------------------------------------------
echo Fast = skips SVM for meeting/demo speed.
echo GPU  = only XGBoost uses GPU; RF/SVM still use CPU.
echo.
set /p "CHOICE=Choose an option [1-9]: "

if "%CHOICE%"=="1" goto DASHBOARD
if "%CHOICE%"=="2" goto CHECK_ENV
if "%CHOICE%"=="3" goto TRAIN_FAST_CPU
if "%CHOICE%"=="4" goto TRAIN_FAST_GPU
if "%CHOICE%"=="5" goto TRAIN_FULL_CPU
if "%CHOICE%"=="6" goto TRAIN_FULL_GPU
if "%CHOICE%"=="7" goto OPEN_OUTPUTS
if "%CHOICE%"=="8" goto INFO
if "%CHOICE%"=="9" goto END

echo.
echo Invalid option. Please choose 1-9.
pause
goto MENU

:TRAIN_FAST_CPU
call :RUN_TRAIN "rf,xgb" "cpu" "FAST CPU training: Random Forest + XGBoost"
goto MENU

:TRAIN_FAST_GPU
call :RUN_TRAIN "rf,xgb" "cuda" "FAST GPU training: Random Forest + XGBoost on CUDA"
goto MENU

:TRAIN_FULL_CPU
call :RUN_TRAIN "rf,svm,xgb" "cpu" "FULL CPU training: RF + SVM + XGBoost"
goto MENU

:TRAIN_FULL_GPU
call :RUN_TRAIN "rf,svm,xgb" "cuda" "FULL GPU training: RF + SVM + XGBoost on CUDA"
goto MENU

:DASHBOARD
cls
color 0A
echo ================================================================
echo OPEN LOCAL WEB DASHBOARD
echo ================================================================
echo URL: %URL%
echo.
echo The dashboard is for meeting presentation:
echo - quick demo reads existing artifacts;
echo - full demo reruns the pipeline;
echo - briefing cards explain model results and improvements.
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
echo Python compile validation:
"%PYTHON_EXE%" -m compileall -q src tools experiments
if errorlevel 1 (
    color 0C
    echo [FAIL] Compile validation found an error.
) else (
    color 0A
    echo [OK] Compile validation passed.
)
echo.
pause
goto MENU

:RUN_TRAIN
set "TRAIN_MODELS=%~1"
set "XGB_DEVICE=%~2"
set "TRAIN_LABEL=%~3"
cls
color 0A
echo ================================================================
echo %TRAIN_LABEL%
echo ================================================================
echo Command:
echo "%PYTHON_EXE%" "src\models\train_model_advanced.py" --models %TRAIN_MODELS% --xgb-device %XGB_DEVICE%
echo.
echo Notes:
echo - Split is group-aware and stratified by group label.
echo - No same group_id is allowed in both train and holdout test.
echo - RF and SVM use CPU. The --xgb-device option affects XGBoost only.
echo - FAST mode is suitable before meetings. FULL mode is better for final reports.
echo.
choice /C YN /M "Start this training now"
if errorlevel 2 exit /b 0
echo.
"%PYTHON_EXE%" "src\models\train_model_advanced.py" --models %TRAIN_MODELS% --xgb-device %XGB_DEVICE%
echo.
if errorlevel 1 (
    color 0C
    echo [ERROR] Training ended with an error. Check the log above.
) else (
    color 0A
    echo [OK] Training finished.
)
echo.
pause
exit /b 0

:OPEN_OUTPUTS
cls
color 0B
echo ================================================================
echo OPEN JOURNAL AND OUTPUTS
echo ================================================================
if exist ".ai-context\journal\2026-05-11.md" (
    echo Opening journal: .ai-context\journal\2026-05-11.md
    start "" ".ai-context\journal\2026-05-11.md"
) else (
    echo Journal file not found: .ai-context\journal\2026-05-11.md
)

if exist "reports\figures" (
    echo Opening reports\figures
    start "" "reports\figures"
)

if exist "models" (
    echo Opening models
    start "" "models"
)

if exist "experiments" (
    echo Opening experiments
    start "" "experiments"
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
echo     Local browser UI for group meetings. "Online" here only means
echo     opened in a browser at 127.0.0.1; it does not require internet.
echo.
echo [3] / [4] FAST training
echo     Runs only RF and XGBoost: --models rf,xgb.
echo     This skips SVM because SVM is usually the slowest part.
echo.
echo [5] / [6] FULL training
echo     Runs RF, SVM, and XGBoost: --models rf,svm,xgb.
echo     Use this when you want the full comparison for reporting.
echo.
echo GPU notes
echo     --xgb-device cuda lets XGBoost use the NVIDIA GPU.
echo     Random Forest, SVM, preprocessing, SMOTE, plots, and file loading
echo     still run on CPU. So CPU + GPU are combined by pipeline stage.
echo.
echo Split notes
echo     The current split is group-aware and uses StratifiedShuffleSplit
echo     at group_id level. It is much faster than the old random search
echo     while still preventing group leakage.
echo.
pause
goto MENU

:END
endlocal
exit /b 0
