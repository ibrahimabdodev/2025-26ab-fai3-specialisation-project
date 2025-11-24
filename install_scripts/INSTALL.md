# DAF Predictive Maintenance - Installation Guide

## Quick Start (Choose ONE method)

### Method 1: Automated Setup (Easiest)

**Windows Batch Script:**
```bash
setup_daf.bat
```

**PowerShell Script:**
```powershell
.\setup_daf.ps1
```

**Linux/macOS Bash Script:**
```bash
chmod +x setup_daf.sh
./setup_daf.sh
```

### Method 2: Using environment.yml

```bash
conda env create -f environment.yml
conda activate daf
python -m ipykernel install --user --name=daf --display-name "DAF Truck Maintenance"
```

### Method 3: Manual Step-by-Step

```bash
# 1. Create environment
conda create -n daf python=3.11 -y
conda activate daf

# 2. Install core packages (pre-compiled, no compiler needed)
conda install -y -c conda-forge \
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

# 3. Install development tools
conda install -y -c conda-forge pytest pytest-cov black isort flake8

# 4. Install remaining packages with pip
pip install sqlalchemy pymssql pyodbc PyPDF2 pdfplumber xgboost lightgbm imbalanced-learn plotly python-dotenv loguru

# 5. Register Jupyter kernel
python -m ipykernel install --user --name=daf --display-name "DAF Truck Maintenance"
```

---

## Usage

### Activate Environment
```bash
conda activate daf
```

### Start Jupyter
```bash
# JupyterLab (recommended)
jupyter lab

# Or Jupyter Notebook
jupyter notebook
```

### In VS Code
1. Open a `.ipynb` file
2. Click "Select Kernel" (top right)
3. Choose "DAF Truck Maintenance"

### Deactivate
```bash
conda deactivate
```

---

## Verify Installation

```bash
conda activate daf
python -c "import numpy, pandas, sklearn, xgboost, lightgbm; print('All packages installed successfully!')"
```

---

## Troubleshooting

**Script permission denied on Linux/macOS?**
```bash
chmod +x setup_daf.sh quick_setup.sh
```

**Kernel not showing in VS Code/Jupyter?**
```bash
conda activate daf
python -m ipykernel install --user --name=daf --display-name "DAF Truck Maintenance" --force
```

**Need to reinstall?**
```bash
conda env remove -n daf
# Then run setup script again
```

**Package conflicts?**
```bash
conda activate daf
conda update --all
```

---

## Project Structure

```
daf-predictive-maintenance/
├── data/               # Data files (SQL, Excel, PDFs, RDW)
├── notebooks/          # Jupyter notebooks
├── src/                # Source code
├── tests/              # Unit tests
├── docs/               # Documentation
├── pyproject.toml      # Poetry config (for reference)
├── environment.yml     # Conda environment
└── README.md
```

---

## Team Members
- Abdo Ibrahim
- Maria Salop
- Lotte van der Scheer
- Sasha Stacie
- Nils Vos

---

## For Poetry Users (Optional)

If you still want to use Poetry alongside conda:

```bash
# Use conda Python with Poetry
conda activate daf
poetry config virtualenvs.create false
poetry install --no-root
```

This tells Poetry to use the active conda environment instead of creating its own.
