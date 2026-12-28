@echo off
title MarkView Pro Ultra
python "%~dp0app.py" %*
if %ERRORLEVEL% NEQ 0 (
    if exist "%~dp0dist\MarkViewPro\MarkViewPro.exe" (
        start "" "%~dp0dist\MarkViewPro\MarkViewPro.exe" %*
    )
)
