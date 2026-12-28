@echo off
cd /d "%~dp0"
python team_demo.py
if errorlevel 1 pause
