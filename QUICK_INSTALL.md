# DAF Predictive Maintenance - Installation Files

Complete conda environment setup for the DAF truck predictive maintenance capstone project at BUAS.

## 📦 Files Included

### Windows
- `setup_daf.bat` - Full automated setup (Command Prompt)
- `setup_daf.ps1` - Full automated setup (PowerShell)
- `quick_setup.bat` - Minimal fast install

### Linux/macOS
- `setup_daf.sh` - Full automated setup (bash)
- `quick_setup.sh` - Minimal fast install

### Cross-Platform
- `environment.yml` - Conda environment specification
- `INSTALL.md` - Detailed installation guide

## 🚀 Quick Start

### Windows Users

**Option 1 - Batch Script (easiest):**
```cmd
setup_daf.bat
```

**Option 2 - PowerShell:**
```powershell
.\setup_daf.ps1
```

**Option 3 - Quick minimal:**
```cmd
quick_setup.bat
```

### Linux/macOS Users

**Make scripts executable first:**
```bash
chmod +x setup_daf.sh quick_setup.sh
```

**Then run:**
```bash
# Full setup
./setup_daf.sh

# Or quick minimal
./quick_setup.sh
```

### All Platforms - Using environment.yml

```bash
conda env create -f environment.yml
conda activate daf
python -m ipykernel install --user --name=daf
```

## 📋 What Gets Installed

### Core Data Science Stack
- Python 3.11
- NumPy 1.24.4 (pre-compiled, no compiler needed!)
- Pandas 2.0.3
- SciPy 1.10.1
- Scikit-learn 1.3.2
- Matplotlib 3.6.3
- Seaborn 0.12.2

### Machine Learning
- XGBoost
- LightGBM
- Imbalanced-learn

### Development Tools
- Jupyter Lab & Notebook
- IPyKernel (for VS Code)
- Pytest & pytest-cov
- Black, isort, flake8

### Database & File Processing
- SQLAlchemy
- pymssql (SQL Server)
- pyodbc
- OpenPyXL (Excel)
- PyPDF2 & pdfplumber (PDFs)

### Other
- Plotly (visualization)
- Requests (API calls)
- python-dotenv (config)
- Loguru (logging)

## ✅ After Installation

**Activate environment:**
```bash
conda activate daf
```

**Start Jupyter:**
```bash
jupyter lab
# or
jupyter notebook
```

**Use in VS Code:**
1. Open `.ipynb` file
2. Click "Select Kernel" (top right)
3. Choose "DAF Truck Maintenance"

**Verify installation:**
```bash
conda activate daf
python -c "import numpy, pandas, sklearn, xgboost; print('✓ All good!')"
```

**Deactivate:**
```bash
conda deactivate
```

## 🔧 Troubleshooting

**Linux/macOS - Permission denied?**
```bash
chmod +x setup_daf.sh
```

**Kernel not appearing?**
```bash
conda activate daf
python -m ipykernel install --user --name=daf --force
```

**Need to reinstall?**
```bash
conda env remove -n daf
# Then run setup script again
```

**Still having issues?**
Check `INSTALL.md` for detailed troubleshooting steps.

## 👥 Team

- Abdo Ibrahim
- Maria Salop
- Lotte van der Scheer
- Sasha Stacie
- Nils Vos

## 📁 Project: DAF Truck Predictive Maintenance

Capstone project at BUAS (Breda University of Applied Sciences) for Van Tilburg-Bastianen, integrating heterogeneous data sources (SQL, Excel, PDFs, RDW registration, rFMS telematics) using CRISP-DM methodology.

## 🆘 Support

If installation fails:
1. Check you have conda installed: `conda --version`
2. Try the minimal quick setup script
3. Check `INSTALL.md` for manual step-by-step instructions
4. Contact team members for help

---

**Note:** These scripts avoid building packages from source by using pre-compiled binaries from conda-forge. No C compiler or admin rights needed!
