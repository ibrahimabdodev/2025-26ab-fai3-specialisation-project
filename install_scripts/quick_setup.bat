@echo off
REM Quick DAF Setup - Minimal version
REM Run this if you just need to get started ASAP

echo Creating DAF environment...
call conda create -n daf python=3.11 -y

echo Installing packages...
call conda activate daf
call conda install -y -c conda-forge numpy pandas scikit-learn matplotlib seaborn jupyter ipykernel
call pip install sqlalchemy pymssql pyodbc xgboost lightgbm plotly loguru python-dotenv

echo Registering kernel...
call python -m ipykernel install --user --name=daf

echo Done! Run: conda activate daf
pause
