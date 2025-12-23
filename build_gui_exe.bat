@echo off
echo Building pdfgrep GUI executable for Windows...
echo.

REM Install dependencies if not already installed
echo Installing dependencies...
pip install -r requirements.txt

REM Build the GUI executable with PyInstaller
echo.
echo Building GUI executable with PyInstaller...
pyinstaller --onefile --windowed --name pdfgrep-gui --icon=NONE pdfgrep_gui.py

echo.
echo Build complete!
echo The GUI executable is located at: dist\pdfgrep-gui.exe
echo.
echo Note: The --windowed flag creates a GUI app without console window.
echo.
pause
