@echo off
cd /d "%~dp0"
python -V
if errorlevel 1 goto fail
python -S run_report.py
if errorlevel 1 goto fail
python -S evaluate_ai.py
if errorlevel 1 goto fail
python -S load_test.py --count 8 --workers 2
if errorlevel 1 goto fail
echo Passed. Review reports and test browser interaction using Start.cmd.
start "" "reports\AutoDiag-Report.html"
pause
exit /b 0
:fail
echo Check failed. Review the first error above.
pause
exit /b 1
