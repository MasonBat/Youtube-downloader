@echo off
setlocal
title Configuration & Lancement du Telechargeur

:: --- Etape 1: Verifier si Python est installe ---
echo Verification de l'installation de Python...
python --version >nul 2>&1

if %errorlevel% equ 0 (
    echo Python est deja installe.
    goto :RunSetup
) else (
    echo Python n'est pas detecte.
    goto :InstallPython
)

:InstallPython
:: --- Etape 2: Tenter d'installer Python via winget ---
echo Tentative d'installation de Python (cela peut prendre quelques minutes)...
echo (Une demande d'elevation (Admin) peut apparaitre.)

:: Installe Python 3 (la version la plus recente) silencieusement
winget install --id Python.Python.3 -e --silent --accept-source-agreements --accept-package-agreements

if %errorlevel% neq 0 (
    echo:
    echo -----------------------------------------------------------------
    echo ECHEC DE L'INSTALLATION AUTOMATIQUE DE PYTHON.
    echo Veuillez l'installer manuellement depuis python.org ou le Microsoft Store.
    echo IMPORTANT: Lors de l'installation, cochez la case "Add Python to PATH".
    echo -----------------------------------------------------------------
    pause
    goto :eof
)

echo:
echo -----------------------------------------------------------------
echo SUCCES : Python a ete installe.
echo Le PATH systeme a ete modifie.
echo VEUILLEZ FERMER CETTE FENETRE ET RELANCER "start.bat"
echo pour continuer l'installation des dependances.
echo -----------------------------------------------------------------
pause
goto :eof


:RunSetup
:: --- Etape 3: Lancer le script d'installation des dependances ---
echo Lancement de l'installation des dependances (requirements.py)...
python requirements.py

if %errorlevel% neq 0 (
    echo:
    echo ECHEC de l'installation des dependances.
    pause
    goto :eof
)

echo Dependances installees avec succes.


:RunApp
:: --- Etape 4: Lancer l'application principale ---
echo Lancement de l'application principale (downloader.py)...
python downloader.py

echo:
echo L'application s'est terminee.
pause
endlocal