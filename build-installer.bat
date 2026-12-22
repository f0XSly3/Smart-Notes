@echo off
echo ========================================
echo Building Smart-Notes installer
echo ========================================
echo.

echo [1/2] Building executable...
cd /d "%~dp0"
if exist "temp_build\dist\Smart-Notes" (
    echo Found existing build, skipping...
) else (
    echo Building with PyInstaller...
    cd temp_build
    call "C:\Users\Натали\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\LocalCache\local-packages\Python313\Scripts\pyinstaller.exe" --windowed --name "Smart-Notes" --clean notes_app.py
    cd ..
)

echo.
echo [2/2] Building installer with Inno Setup...
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
) else (
    set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
)

if exist "%ISCC%" (
    "%ISCC%" "installer\Smart-Notes.iss"
    echo.
    echo ========================================
    echo Done! Installer is in installer/ folder
    echo ========================================
) else (
    echo.
    echo ERROR: Inno Setup not found!
    echo Please install it from: https://jrsoftware.org/isdl.php
    echo ========================================
)

pause
