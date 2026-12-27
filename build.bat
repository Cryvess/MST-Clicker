@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt || goto fail
python -m PyInstaller --noconfirm --clean --onedir --windowed --name "MST Clicker" --icon assets\logo.ico --add-data "assets;assets" main.py || goto fail
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (echo Install Inno Setup 6 from jrsoftware.org, then run this again. & goto fail)
"%ISCC%" installer.iss || goto fail
echo Done: release\MSTClicker-Setup.exe
pause
exit /b 0
:fail
echo Build failed.
pause
exit /b 1
