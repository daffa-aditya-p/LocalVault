@echo off
REM ========================================
REM LocalVault - Automated Build Script
REM Builds standalone executable using PyInstaller
REM ========================================

echo.
echo ============================================
echo    LocalVault - Automated Build Script
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.9+ and try again.
    pause
    exit /b 1
)

echo [INFO] Python found: 
python --version
echo.

REM Check if PyInstaller is installed
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [WARN] PyInstaller not found. Installing...
    pip install pyinstaller
    echo.
)

echo ============================================
echo    Step 1/5: Cleaning previous builds
echo ============================================
echo.

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
del /q *.spec 2>nul

echo [OK] Cleanup complete
echo.

echo ============================================
echo    Step 2/5: Checking dependencies
echo ============================================
echo.

pip show PySide6 >nul 2>&1
if errorlevel 1 (
    echo [ERROR] PySide6 not installed!
    echo Installing dependencies...
    pip install -r requirements.txt
)

pip show cryptography >nul 2>&1
if errorlevel 1 (
    echo [ERROR] cryptography not installed!
    echo Installing dependencies...
    pip install -r requirements.txt
)

echo [OK] All dependencies satisfied
echo.

echo ============================================
echo    Step 3/5: Building executable
echo ============================================
echo.
echo This may take 5-10 minutes...
echo.

pyinstaller --name="LocalVault" ^
            --onefile ^
            --windowed ^
            --add-data "ui/styles.qss;ui" ^
            --hidden-import=PySide6.QtCore ^
            --hidden-import=PySide6.QtGui ^
            --hidden-import=PySide6.QtWidgets ^
            --hidden-import=cryptography ^
            --exclude-module=matplotlib ^
            --exclude-module=numpy ^
            --exclude-module=pandas ^
            --clean ^
            main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed!
    echo Check the error messages above.
    pause
    exit /b 1
)

echo.
echo [OK] Build complete
echo.

echo ============================================
echo    Step 4/5: Testing executable
echo ============================================
echo.

if not exist "dist\LocalVault.exe" (
    echo [ERROR] LocalVault.exe not found in dist folder!
    pause
    exit /b 1
)

echo [OK] Executable created successfully
echo.
echo File location: dist\LocalVault.exe

REM Get file size
for %%A in ("dist\LocalVault.exe") do (
    set size=%%~zA
)
set /a sizeMB=%size% / 1048576
echo File size: %sizeMB% MB
echo.

echo ============================================
echo    Step 5/5: Creating distribution package
echo ============================================
echo.

REM Create distribution folder
set DIST_FOLDER=LocalVault_v1.0.0
if exist %DIST_FOLDER% rmdir /s /q %DIST_FOLDER%
mkdir %DIST_FOLDER%

REM Copy files
copy "dist\LocalVault.exe" "%DIST_FOLDER%\" >nul
copy "README.md" "%DIST_FOLDER%\README.txt" >nul
copy "QUICKSTART.md" "%DIST_FOLDER%\QUICKSTART.txt" >nul

echo [OK] Distribution package created: %DIST_FOLDER%\
echo.

echo ============================================
echo    Build Summary
echo ============================================
echo.
echo [OK] Build successful!
echo.
echo Executable: dist\LocalVault.exe
echo Size: %sizeMB% MB
echo Distribution: %DIST_FOLDER%\
echo.
echo To test the executable:
echo   1. Navigate to: dist\
echo   2. Double-click: LocalVault.exe
echo.
echo To distribute:
echo   - Zip the folder: %DIST_FOLDER%\
echo   - Share the ZIP file with users
echo.
echo ============================================

pause
