@echo off
cd /d "%~dp0"
if exist "reports\AutoDiag-Report.html" del "reports\AutoDiag-Report.html"
python run_report.py
set "rc=%errorlevel%"
if exist "reports\AutoDiag-Report.html" start "" "reports\AutoDiag-Report.html"
if not "%rc%"=="0" pause
exit /b %rc%
