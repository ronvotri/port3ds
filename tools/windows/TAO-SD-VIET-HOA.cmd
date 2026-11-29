@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title Resident Evil 4 - Viet hoa boi Votri Valley
"%~dp0_internal\python\python.exe" -X utf8 "%~dp0tools\windows\one_click.py"
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo Tao SD chua hoan tat. Xem thong bao va thu muc logs.
pause
exit /b %RESULT%
