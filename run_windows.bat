@echo off
echo ==========================================
echo PrimeDocs - e-Stamp Certificate Extractor
echo ==========================================
echo.
rem Stage 1 (report Section 5): launcher sets the database connection URL and
rem Tesseract paths, then starts the Streamlit application.
rem
rem Standalone mode (embedded SQLite): leave PRIMEDOCS_DATABASE_URL unset.
rem Shared cloud tracking (Neon PostgreSQL), set it once, e.g.:
rem   set PRIMEDOCS_DATABASE_URL=postgresql://user:pass@host/dbname?sslmode=require
if defined PRIMEDOCS_DATABASE_URL set DATABASE_URL=%PRIMEDOCS_DATABASE_URL%
if defined DATABASE_URL (
    echo Data layer: shared cloud PostgreSQL ^(Neon^)
) else (
    echo Data layer: embedded SQLite ^(standalone^)
)
if exist "%~dp0.venv\Scripts\python.exe" (
    set PY=%~dp0.venv\Scripts\python.exe
) else (
    set PY=python
)
echo Starting Streamlit...
"%PY%" -m streamlit run app.py
pause
