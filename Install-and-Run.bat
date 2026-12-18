@echo off
setlocal
cd /d "%~dp0"
title WinToolkit Python 0.3.1 Setup

echo.
echo ========================================
echo   WinToolkit Python 0.3.1
echo   Setup and launch
echo ========================================
echo.

where py >nul 2>&1
if errorlevel 1 (
  echo ERROR: The Python launcher was not found.
  echo Install Python 3.10 or newer from https://www.python.org/downloads/windows/
  echo During setup, enable the Python launcher and Tcl/Tk.
  echo.
  pause
  exit /b 1
)

py -3 --version
if errorlevel 1 (
  echo ERROR: Python 3 could not be started.
  echo Install Python 3.10 or newer, then run this file again.
  echo.
  pause
  exit /b 1
)

if not exist "pyproject.toml" (
  echo ERROR: pyproject.toml is missing.
  echo Extract the complete ZIP, then run this file from the folder
  echo that contains pyproject.toml. Do not run it inside python_port.
  echo.
  pause
  exit /b 1
)

echo Installing WinToolkit...
py -3 -m pip install .
if errorlevel 1 (
  echo.
  echo ERROR: Installation failed. Copy the messages above when asking for help.
  echo.
  pause
  exit /b 1
)

echo.
echo Starting WinToolkit GUI...
py -3 -c "from python_port.launcher import launch_gui; launch_gui()"
if errorlevel 1 (
  echo.
  echo The GUI did not start successfully. Check the error shown above.
  echo.
  pause
  exit /b 1
)

endlocal
