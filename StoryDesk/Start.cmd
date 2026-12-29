@echo off
cd /d "%~dp0"
py -3 -X utf8 editor.py
if errorlevel 1 pause
