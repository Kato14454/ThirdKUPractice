@echo off
if "%1"=="test" goto test
if "%1"=="run" goto run
echo Usage: run.bat [test^|run]
exit /b 1

:test
python -m unittest discover -s tests -t .
exit /b %errorlevel%

:run
python -m src.asm tests\data\spec_test.csv out.bin --test
exit /b %errorlevel%