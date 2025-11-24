# Makefile for DAF Predictive Maintenance Project
# Linux/macOS users can use: make install, make clean, etc.

.PHONY: help install quick clean kernel jupyter test lint format

help:
	@echo "DAF Predictive Maintenance - Make Commands"
	@echo ""
	@echo "Usage:"
	@echo "  make install    - Full installation (all packages)"
	@echo "  make quick      - Quick minimal installation"
	@echo "  make clean      - Remove conda environment"
	@echo "  make kernel     - Register Jupyter kernel"
	@echo "  make jupyter    - Start Jupyter Lab"
	@echo "  make test       - Run pytest"
	@echo "  make lint       - Run flake8"
	@echo "  make format     - Format code with black & isort"
	@echo "  make verify     - Verify installation"

install:
	@echo "Creating conda environment 'daf'..."
	@conda env remove -n daf -y 2>/dev/null || true
	@conda create -n daf python=3.11 -y
	@echo "Installing packages..."
	@conda install -n daf -y -c conda-forge \
		numpy=1.24.4 pandas=2.0.3 scipy=1.10.1 \
		scikit-learn=1.3.2 matplotlib=3.6.3 seaborn=0.12.2 \
		jupyter ipykernel notebook openpyxl xlrd requests \
		pytest pytest-cov black isort flake8
	@conda run -n daf pip install --no-cache-dir \
		sqlalchemy pymssql pyodbc PyPDF2 pdfplumber \
		xgboost lightgbm imbalanced-learn plotly \
		python-dotenv loguru
	@conda run -n daf python -m ipykernel install --user --name=daf --display-name "DAF Truck Maintenance"
	@echo ""
	@echo "✓ Installation complete! Run: conda activate daf"

quick:
	@echo "Quick installation..."
	@conda create -n daf python=3.11 -y
	@conda install -n daf -y -c conda-forge \
		numpy pandas scikit-learn matplotlib seaborn jupyter ipykernel
	@conda run -n daf pip install \
		sqlalchemy pymssql pyodbc xgboost lightgbm plotly loguru python-dotenv
	@conda run -n daf python -m ipykernel install --user --name=daf
	@echo ""
	@echo "✓ Quick install complete! Run: conda activate daf"

clean:
	@echo "Removing conda environment 'daf'..."
	@conda env remove -n daf -y
	@jupyter kernelspec uninstall daf -y 2>/dev/null || true
	@echo "✓ Environment removed"

kernel:
	@echo "Registering Jupyter kernel..."
	@conda run -n daf python -m ipykernel install --user --name=daf --display-name "DAF Truck Maintenance" --force
	@echo "✓ Kernel registered"

jupyter:
	@echo "Starting Jupyter Lab..."
	@conda run -n daf jupyter lab

notebook:
	@echo "Starting Jupyter Notebook..."
	@conda run -n daf jupyter notebook

test:
	@echo "Running tests..."
	@conda run -n daf pytest tests/ -v

lint:
	@echo "Running flake8..."
	@conda run -n daf flake8 src/ tests/

format:
	@echo "Formatting code..."
	@conda run -n daf black src/ tests/
	@conda run -n daf isort src/ tests/
	@echo "✓ Code formatted"

verify:
	@echo "Verifying installation..."
	@conda run -n daf python -c "import numpy, pandas, sklearn, xgboost, lightgbm; print('✓ All packages imported successfully!')"
	@conda run -n daf python -c "print('Python:', __import__('sys').version)"
	@conda run -n daf python -c "import numpy; print('NumPy:', numpy.__version__)"
	@conda run -n daf python -c "import pandas; print('Pandas:', pandas.__version__)"
	@conda run -n daf python -c "import sklearn; print('Scikit-learn:', sklearn.__version__)"
