@echo off
title DNA Hizalama
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 baslat.py
) else (
    python baslat.py
)

if errorlevel 1 (
    echo.
    echo Uygulama baslatilamadi. Python 3.11 veya ustu kurulu olmali:
    echo https://www.python.org/downloads/
    pause
)
