@echo off
echo ===============================================
echo Scrypto LLM POC - Windows Installation Guide
echo ===============================================
echo.

echo Checking current setup...
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] Python not found
    echo     Install from: https://python.org
    goto :end
) else (
    echo [✓] Python found
)

:: Check if pip packages are installed
python -c "import google.generativeai" >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Installing Python packages...
    pip install google-generativeai streamlit requests python-dotenv colorama
) else (
    echo [✓] Python packages found
)

:: Check Rust/Cargo (optional)
cargo --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Cargo not found - Demo mode will be used
    echo     For full testing, install Rust from: https://rustup.rs/
) else (
    echo [✓] Cargo found
)

:: Check API key
if exist .env (
    findstr /C:"GEMINI_API_KEY=" .env >nul
    if %errorlevel% neq 0 (
        echo [!] Add your Gemini API key to .env file
    ) else (
        echo [✓] API key configured
    )
) else (
    echo [!] Create .env file with your Gemini API key
    echo     Get key from: https://aistudio.google.com/app/apikey
)

echo.
echo ===============================================
echo Ready to run:
echo   python scripts/auto_gen.py     (Demo)
echo   streamlit run ui/ui.py         (Web UI)
echo ===============================================

:end
pause