@echo off
echo Building pdfgrep.exe for Windows...
echo.

REM Install dependencies if not already installed
echo Installing dependencies...
pip install -r requirements.txt

REM Build the executable with PyInstaller
echo.
echo Building executable with PyInstaller...
pyinstaller --onefile --name pdfgrep --console pdfgrepForWindows.py

echo.
echo Build complete!
echo The executable is located at: dist\pdfgrep.exe
echo.
pause
