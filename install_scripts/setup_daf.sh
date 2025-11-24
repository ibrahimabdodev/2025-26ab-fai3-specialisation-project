#!/bin/bash
# DAF Predictive Maintenance Setup Script
# Linux/macOS version

set -e  # Exit on error

echo "========================================"
echo "DAF Predictive Maintenance Setup"
echo "========================================"
echo ""

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "ERROR: Conda not found!"
    echo "Please install Miniconda or Anaconda first."
    echo "Download from: https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

echo "Step 1: Removing existing 'daf' environment (if any)..."
conda env remove -n daf -y 2>/dev/null || true

echo ""
echo "Step 2: Creating conda environment 'daf'..."
conda create -n daf python=3.11 -y

echo ""
echo "Step 3: Installing core packages with conda..."
conda install -n daf -y -c conda-forge \
    numpy=1.24.4 \
    pandas=2.0.3 \
    scipy=1.10.1 \
    scikit-learn=1.3.2 \
    matplotlib=3.6.3 \
    seaborn=0.12.2 \
    jupyter \
    ipykernel \
    notebook \
    openpyxl \
    xlrd \
    requests

echo ""
echo "Step 4: Installing development tools..."
conda install -n daf -y -c conda-forge pytest pytest-cov black isort flake8

echo ""
echo "Step 5: Installing additional packages with pip..."
conda run -n daf pip install --no-cache-dir \
    sqlalchemy \
    pymssql \
    pyodbc \
    PyPDF2 \
    pdfplumber \
    xgboost \
    lightgbm \
    imbalanced-learn \
    plotly \
    python-dotenv \
    loguru

echo ""
echo "Step 6: Registering Jupyter kernel..."
conda run -n daf python -m ipykernel install --user --name=daf --display-name "DAF Truck Maintenance"

echo ""
echo "========================================"
echo "Installation Complete!"
echo "========================================"
echo ""
echo "To activate the environment:"
echo "  conda activate daf"
echo ""
echo "To start Jupyter:"
echo "  jupyter lab"
echo "  or"
echo "  jupyter notebook"
echo ""
echo "To deactivate:"
echo "  conda deactivate"
echo ""
