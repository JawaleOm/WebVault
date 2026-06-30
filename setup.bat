@echo off
echo =========================================================
echo WebVault Setup script for Windows
echo =========================================================

REM Create directories
echo Creating backend uploads, exports, and logs directories...
if not exist webvault-backend\uploads mkdir webvault-backend\uploads
if not exist webvault-backend\exports mkdir webvault-backend\exports
if not exist webvault-backend\logs mkdir webvault-backend\logs

REM Copy .env if not exists
if not exist .env (
    echo Copying .env.example to .env...
    copy .env.example .env
)

REM Setup backend virtual environment
echo Setting up Python virtual environment...
cd webvault-backend
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate

echo Installing Python requirements...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Installing Playwright browsers...
playwright install

echo Running database migrations...
call alembic stamp head
call alembic upgrade head

echo Seeding database...
python app/utils/seed.py

cd ..

REM Setup frontend
echo Setting up frontend...
cd webvault-frontend
echo Installing Node modules...
call npm install

echo =========================================================
echo Setup Completed Successfully!
echo =========================================================
echo.
echo To run the application:
echo 1. In one terminal, start the Backend API:
echo    cd webvault-backend
echo    venv\Scripts\activate
echo    uvicorn main:app --reload --port 8000
echo.
echo 2. In another terminal, start the Frontend:
echo    cd webvault-frontend
echo    npm run dev
echo =========================================================
cd ..
