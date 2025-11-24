#!/bin/bash
# Quick DAF Setup - Minimal version for Linux/macOS
# Run this if you just need to get started ASAP

set -e

echo "Creating DAF environment..."
conda create -n daf python=3.11 -y

echo "Installing packages..."
conda install -n daf -y -c conda-forge \
    numpy pandas scikit-learn matplotlib seaborn jupyter ipykernel

conda run -n daf pip install \
    sqlalchemy pymssql pyodbc xgboost lightgbm plotly loguru python-dotenv

echo "Registering kernel..."
conda run -n daf python -m ipykernel install --user --name=daf

echo ""
echo "Done! Run: conda activate daf"
