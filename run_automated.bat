@echo off
REM FileWatcher Automated Daily Execution
REM This script handles Outlook authorization automatically

echo Starting FileWatcher Daily Check - Automated Mode
echo ======================================================
echo Time: %date% %time%
echo.

REM Set environment variables for automation
set FILEWATCHER_AUTOMATED=1
set OUTLOOK_AUTO_APPROVE=1
set PYTHONUNBUFFERED=1

REM Change to script directory
cd /d "%~dp0"

REM Run the main application
echo Running FileWatcher application...
python main.py --automated

REM Check exit code
if %errorlevel% equ 0 (
    echo.
    echo [SUCCESS] Report generated successfully!
    echo Time completed: %date% %time%
) else (
    echo.
    echo [ERROR] Application failed with code %errorlevel%
    echo Time failed: %date% %time%
)

REM Log the execution
echo %date% %time% - Execution completed with code %errorlevel% >> automation.log

REM Keep window open for 10 seconds in case of errors
timeout /t 10 /nobreak > nul
