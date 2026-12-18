@echo off
setlocal
cd /d "%~dp0"
if /i "%~d0"=="C:" (
  echo [STOP] Please move this toolkit to a non-C drive first.
  pause
  exit /b 2
)
set "STARUML_SOURCE=%~1"
if not defined STARUML_SOURCE set /p "STARUML_SOURCE=StarUML V8 original installation directory: "
if not defined STARUML_SOURCE (
  echo [STOP] No StarUML directory was selected.
  pause
  exit /b 2
)
set "PYTHONDONTWRITEBYTECODE=1"
py -3 -B tools\localization_update.py build "%STARUML_SOURCE%" --output "%~dp0workspace\localization-updates"
if errorlevel 1 goto failed
echo.
echo Matching completed. Read workspace\localization-updates\scan.json and pending-translations.json.
echo StarUML itself was not updated or modified. Runtime and user validation are still required.
pause
exit /b 0
:failed
echo.
echo Matching stopped safely. The previous successful candidate, if any, was retained.
pause
exit /b 1
