# ML Project Folder Structure Guide

## 📁 Project Organization

### **📂 .github**
- **Purpose**: GitHub-specific configuration files
- **What goes here**: 
  - Workflow files for CI/CD (`.yml` files)
  - Issue templates, pull request templates
  - GitHub Actions automation scripts

### **📂 docs**
- **Purpose**: Project documentation
- **What goes here**:
  - Model architecture explanations
  - Setup and deployment guides
  - Research notes and references

### **📂 models**
- **Purpose**: Trained model artifacts and related files
- **What goes here**:
  - Serialized model files (`.pkl`, `.joblib`, `.pt`, `.h5`)
  - Model checkpoints during training
  - Model metadata and configuration
  - **Note**: Add to `.gitignore` if files are large

### **📂 notebooks**
- **Purpose**: Jupyter notebooks for exploration and analysis
- **What goes here**:
  - Data exploration notebooks
  - Experimental model training
  - Visualization and analysis
  - Proof-of-concept work
  - **Naming convention**: Use numbers for order (e.g., `01_data_exploration.ipynb`)

### **📂 reports**
- **Purpose**: Generated analysis reports and presentations
- **What goes here**:
  - Final reports (PDF, HTML)
  - Generated figures and charts
  - Model performance summaries
  - Presentation slides
  - Executive summaries

---------------------------------------------
### **📂 src** (Main source code)
This is where your production-ready Python code lives:

#### **📂 src/data**
- **Purpose**: Data handling and preprocessing
- **What goes here**:
  - Data downloading scripts
  - Data cleaning and transformation
  - Data validation functions
  - ETL pipeline scripts

#### **📂 src/feature**
- **Purpose**: Feature engineering and selection
- **What goes here**:
  - Feature extraction functions
  - Feature transformation pipelines
  - Feature selection algorithms
  - Custom feature engineering logic

#### **📂 src/modelling**
- **Purpose**: Model training, prediction, and evaluation
- **What goes here**:
  - Model training scripts
  - Inference/prediction functions
  - Model evaluation metrics
  - Custom model classes and architectures

#### **📂 src/utils**
- **Purpose**: Utility functions and helpers
- **What goes here**:
  - Configuration management
  - Logging setup
  - Common helper functions
  - Constants and global variables
  - Any scripts you don't know the place for

#### **📂 src/visualisation**
- **Purpose**: Plotting and visualization functions
- **What goes here**:
  - Chart generation functions
  - Dashboard creation scripts
  - Custom plotting utilities
  - Report generation helpers

### **📂 tests**
- **Purpose**: Unit tests and test files
- **What goes here**:
  - Test files for each module (`test_*.py`)
  - Test data fixtures
  - Integration tests
  - Performance benchmarks
  - **Run with**: `pytest` from project root

---------------------------------------------
## 🎯 Best Practices

### **File Naming Conventions**
- Use lowercase with underscores: `data_processor.py`
- Number notebooks for order: `01_exploration.ipynb`
- Be descriptive: `turbocharger_fail_model.py` not `model.py`

### **What NOT to commit**
Add these to `.gitignore`:
- Large data files (use DVC instead)
- Model artifacts (unless small)
- Environment files (`.env`)
- IDE files (`.vscode/`, `.idea/`)
- Cache files (`__pycache__/`, `.pytest_cache/`)

### **Import Structure**
```python
# Example: src/modelling/train.py
from src.data.preprocess import clean_data
from src.feature.build_features import engineer_features
from src.utils.config import load_config
```

### **Entry Points**
Create script files in the root:
- `train_model.py` - Main training script
- `run_pipeline.py` - Full ML pipeline
- `deploy.py` - Deployment script

## 🚀 Getting Started
1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Check out notebooks for exploration
4. Run scripts from project root
5. Add tests as you develop

## 📋 Quick Reference
- **Exploring data?** → `notebooks/`
- **Writing production code?** → `src/`
- **Need to document something?** → `docs/`
- **Generated a plot/report?** → `reports/`
- **Trained a model?** → `models/` (if not to big, else ...)
- **Writing tests?** → `tests/`