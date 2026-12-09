@echo off
if "%1"=="test" goto test
if "%1"=="run" goto run
if "%1"=="copy" goto copy
if "%1"=="le" goto le
if "%1"=="task" goto task
if "%1"=="example" goto example
echo Usage: run.bat [test^|run^|copy^|le^|task^|example N]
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

:le
python -m src.asm tests\data\le_test.csv out.bin
if errorlevel 1 exit /b 1
python -m src.vm out.bin dump.xml 200 202
exit /b %errorlevel%

:task
python -m src.asm examples\vector_task.csv out.bin
if errorlevel 1 exit /b 1
python -m src.vm out.bin dump.xml 300 317
exit /b %errorlevel%

:example
python -m src.asm examples\vector_example_%2.csv out.bin
if errorlevel 1 exit /b 1
python -m src.vm out.bin dump.xml 300 317
exit /b %errorlevel%