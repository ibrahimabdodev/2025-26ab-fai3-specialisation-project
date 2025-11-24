# DAF Predictive Maintenance Setup Script
# PowerShell version

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "DAF Predictive Maintenance Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if conda is available
$condaExists = Get-Command conda -ErrorAction SilentlyContinue
if (-not $condaExists) {
    Write-Host "ERROR: Conda not found!" -ForegroundColor Red
    Write-Host "Please install Miniconda or Anaconda first." -ForegroundColor Yellow
    Write-Host "Download from: https://docs.conda.io/en/latest/miniconda.html" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Step 1: Removing existing 'daf' environment (if any)..." -ForegroundColor Yellow
conda env remove -n daf -y 2>$null

Write-Host "Step 2: Creating conda environment 'daf'..." -ForegroundColor Yellow
conda create -n daf python=3.11 -y
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to create conda environment" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "Step 3: Installing core packages with conda..." -ForegroundColor Yellow
conda install -n daf -y numpy=1.24.4 pandas=2.0.3 scipy=1.10.1 scikit-learn=1.3.2 matplotlib=3.6.3 seaborn=0.12.2 jupyter ipykernel notebook openpyxl xlrd requests -c conda-forge

Write-Host ""
Write-Host "Step 4: Installing development tools..." -ForegroundColor Yellow
conda install -n daf -y pytest pytest-cov black isort flake8 -c conda-forge

Write-Host ""
Write-Host "Step 5: Installing additional packages with pip..." -ForegroundColor Yellow
conda run -n daf pip install --no-cache-dir sqlalchemy pymssql pyodbc PyPDF2 pdfplumber xgboost lightgbm imbalanced-learn plotly python-dotenv loguru

Write-Host ""
Write-Host "Step 6: Registering Jupyter kernel..." -ForegroundColor Yellow
conda run -n daf python -m ipykernel install --user --name=daf --display-name "DAF Truck Maintenance"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "To activate the environment:" -ForegroundColor Cyan
Write-Host "  conda activate daf" -ForegroundColor White
Write-Host ""
Write-Host "To start Jupyter:" -ForegroundColor Cyan
Write-Host "  jupyter lab" -ForegroundColor White
Write-Host "  or" -ForegroundColor White
Write-Host "  jupyter notebook" -ForegroundColor White
Write-Host ""
Write-Host "To deactivate:" -ForegroundColor Cyan
Write-Host "  conda deactivate" -ForegroundColor White
Write-Host ""

Read-Host "Press Enter to exit"
