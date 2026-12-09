@echo off
if "%1"=="test" goto test
if "%1"=="run" goto run
if "%1"=="copy" goto copy
echo Usage: run.bat [test^|run^|copy]
exit /b 1

:test
python -m unittest discover -s tests -t .
exit /b %errorlevel%

:run
python -m src.asm tests\data\spec_test.csv out.bin --test
exit /b %errorlevel%

:copy
python -m src.asm tests\data\copy_array.csv out.bin
if errorlevel 1 exit /b 1
python -m src.vm out.bin dump.xml 100 109
exit /b %errorlevel%