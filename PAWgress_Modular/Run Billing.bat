@echo off
setlocal
title PAWgress - Local Billing
pushd "%~dp0" || goto folder_error
set "APP=main.py"
if not exist "%APP%" goto missing
py -3 -c "import tkinter, sqlite3" >nul 2>&1
if not errorlevel 1 goto use_py
python -c "import tkinter, sqlite3; import sys; assert sys.version_info.major == 3" >nul 2>&1
if not errorlevel 1 goto use_python
echo Python 3 with Tkinter and SQLite was not found.
echo Install Python 3 from https://www.python.org/downloads/ and enable Add Python to PATH.
goto failed
:use_py
py -3 "%APP%" --billing
if errorlevel 1 goto run_error
goto done
:use_python
python "%APP%" --billing
if errorlevel 1 goto run_error
goto done
:missing
echo Cannot find "%APP%".
echo Keep this batch file in the same folder as the Python file.
goto failed
:run_error
echo.
echo PAWgress exited with an error. See the message above.
goto failed
:folder_error
echo Cannot open the launcher folder.
pause
exit /b 1
:failed
pause
popd
exit /b 1
:done
popd
exit /b 0
