"""
DATA QUALITY REPORT GENERATOR
==============================
Generates comprehensive markdown DQ reports for truck maintenance datasets.
Usage:
    python generate_dq_reports.py
    
Outputs:
    - dq_report_combined_features.md
    - dq_report_merged_target.md
    - dq_report_timeseries_labeled.md
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_FILES = {
    'timeseries_labeled': r"C:\Users\sasha\Downloads\vehicle_data_labeled_with_features.parquet"
}

OUTPUT_DIR = Path(r"C:\Users\sasha\Documents\GitHub\2025-26ab-fai3-specialisation-project-team-tb_predictive_maintainance\notebooks\excel_dq_report")

# Note: Date ranges are calculated dynamically at runtime
DOMAIN_CHECKS = {
    'mileage_max_reasonable': 2_000_000,  # 2M km is extreme but possible for fleet trucks
    'mileage_min_reasonable': 0,
    'cost_max_reasonable': 200_000,  # €200k for a single vehicle total is extreme
    'cost_min_reasonable': 0,
    'age_max_reasonable': 25,  # years - older than this is suspicious
    'service_count_max_reasonable': 100,  # more than 100 services is unusual
    'health_score_range': (0, 10),
    'risk_score_max': 30,
    'valid_date_min': '2000-01-01',  # DAF data shouldn't be before 2000
    'valid_date_max': None,  # Calculated dynamically (today + 90 days)
}

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def load_data(filepath):
    """Load parquet file with error handling."""
    try:
        df = pd.read_parquet(filepath)
        return df, None
    except Exception as e:
        return None, str(e)

def safe_describe(series, percentiles=[0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]):
    """Describe numeric series with extended percentiles. Returns dict with standard keys."""
    try:
        desc = series.describe(percentiles=percentiles)
        
        # Convert to dict with standard keys (handles different pandas versions)
        result = {
            'count': desc.loc['count'] if 'count' in desc.index else len(series.dropna()),
            'mean': desc.loc['mean'] if 'mean' in desc.index else series.mean(),
            'std': desc.loc['std'] if 'std' in desc.index else series.std(),
            'min': desc.loc['min'] if 'min' in desc.index else series.min(),
            '1%': desc.loc['1%'] if '1%' in desc.index else series.quantile(0.01),
            '5%': desc.loc['5%'] if '5%' in desc.index else series.quantile(0.05),
            '25%': desc.loc['25%'] if '25%' in desc.index else series.quantile(0.25),
            '50%': desc.loc['50%'] if '50%' in desc.index else series.quantile(0.50),
            '75%': desc.loc['75%'] if '75%' in desc.index else series.quantile(0.75),
            '95%': desc.loc['95%'] if '95%' in desc.index else series.quantile(0.95),
            '99%': desc.loc['99%'] if '99%' in desc.index else series.quantile(0.99),
            'max': desc.loc['max'] if 'max' in desc.index else series.max(),
        }
        return result
    except Exception as e:
        # Fallback: calculate manually
        return {
            'count': len(series.dropna()),
            'mean': series.mean(),
            'std': series.std(),
            'min': series.min(),
            '1%': series.quantile(0.01),
            '5%': series.quantile(0.05),
            '25%': series.quantile(0.25),
            '50%': series.quantile(0.50),
            '75%': series.quantile(0.75),
            '95%': series.quantile(0.95),
            '99%': series.quantile(0.99),
            'max': series.max(),
        }

def detect_outliers_iqr(series, multiplier=3.0):
    """Detect outliers using IQR method (generous 3x for truck data)."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr
    outliers = series[(series < lower) | (series > upper)]
    return len(outliers), lower, upper

def check_date_validity(series, col_name):
    """Check if dates are within reasonable range for truck maintenance data."""
    try:
        dates = pd.to_datetime(series, errors='coerce')
        valid_dates = dates.dropna()
        
        issues = []
        
        # Check for ancient dates (before 2000)
        ancient = valid_dates[valid_dates < DOMAIN_CHECKS['valid_date_min']]
        if len(ancient) > 0:
            issues.append(f"⚠️ {len(ancient):,} dates before {DOMAIN_CHECKS['valid_date_min']}")
        
        # Check for future dates beyond reasonable scheduling window
        # Allow 90 days ahead for scheduled maintenance (realistic for fleet planning)
        today = pd.Timestamp.now()
        max_future = today + pd.Timedelta(days=90)
        
        far_future = valid_dates[valid_dates > max_future]
        if len(far_future) > 0:
            issues.append(f"⚠️ {len(far_future):,} dates more than 90 days in future (beyond {max_future.strftime('%Y-%m-%d')})")
        
        return issues, valid_dates.min(), valid_dates.max()
    except:
        return ["❌ Date parsing failed"], None, None

def calculate_correlation_issues(df, threshold=0.95):
    """Find highly correlated feature pairs (multicollinearity check)."""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) < 2:
        return []
    
    corr_matrix = df[numeric_cols].corr().abs()
    
    # Get upper triangle
    upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
    
    # Find high correlations
    high_corr = []
    for col in upper.columns:
        high = upper[col][upper[col] > threshold].sort_values(ascending=False)
        for idx, val in high.items():
            high_corr.append((col, idx, val))
    
    return high_corr

# ============================================================================
# REPORT GENERATORS
# ============================================================================

def generate_header(dataset_name, df):
    """Generate report header."""
    lines = [
        f"# Data Quality Report: {dataset_name}",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Rows:** {len(df):,}  ",
        f"**Columns:** {len(df.columns)}  ",
        "",
        "---",
        ""
    ]
    return lines

def generate_overview(df):
    """Generate dataset overview section."""
    lines = [
        "## 1. Dataset Overview",
        "",
        "### Shape & Memory",
        f"- **Rows:** {len(df):,}",
        f"- **Columns:** {len(df.columns)}",
        f"- **Memory Usage:** {df.memory_usage(deep=True).sum() / 1024**2:.1f} MB",
        "",
        "### Column Types",
        ""
    ]
    
    dtype_counts = df.dtypes.value_counts()
    for dtype, count in dtype_counts.items():
        lines.append(f"- **{dtype}:** {count} columns")
    
    lines.append("")
    return lines

def generate_missing_analysis(df):
    """Generate missing data analysis."""
    lines = [
        "## 2. Missing Data Analysis",
        "",
        "### Overall Completeness",
        f"- **Total cells:** {df.size:,}",
        f"- **Missing cells:** {df.isna().sum().sum():,}",
        f"- **Completeness:** {(1 - df.isna().sum().sum() / df.size) * 100:.2f}%",
        "",
        "### Missing by Column (>0% missing)",
        "",
        "| Column | Missing | % Missing | Status |",
        "|--------|---------|-----------|--------|"
    ]
    
    missing = df.isna().sum()
    missing_pct = (missing / len(df) * 100)
    missing_df = pd.DataFrame({
        'missing': missing,
        'pct': missing_pct
    }).sort_values('pct', ascending=False)
    
    critical_cols = ['VIN', 'service_count', 'total_cost']
    
    for col, row in missing_df[missing_df['missing'] > 0].iterrows():
        status = "🔴 CRITICAL" if col in critical_cols and row['pct'] > 5 else \
                 "⚠️ WARNING" if row['pct'] > 50 else \
                 "✅ OK"
        lines.append(f"| `{col}` | {int(row['missing']):,} | {row['pct']:.2f}% | {status} |")
    
    if missing_df[missing_df['missing'] > 0].empty:
        lines.append("| *No missing data* | 0 | 0% | ✅ PERFECT |")
    
    lines.append("")
    return lines

def generate_duplicate_analysis(df):
    """Generate duplicate analysis."""
    lines = [
        "## 3. Duplicate Analysis",
        ""
    ]
    
    # Check for duplicate rows
    dup_rows = df.duplicated().sum()
    lines.append(f"### Full Row Duplicates")
    lines.append(f"- **Count:** {dup_rows:,}")
    lines.append(f"- **Status:** {'✅ OK' if dup_rows == 0 else '⚠️ WARNING'}")
    lines.append("")
    
    # Check VIN duplicates (critical for vehicle-level data)
    if 'VIN' in df.columns:
        vin_dups = df.duplicated(subset=['VIN']).sum()
        lines.append(f"### VIN Duplicates")
        lines.append(f"- **Count:** {vin_dups:,}")
        lines.append(f"- **Status:** {'✅ OK' if vin_dups == 0 else '🔴 CRITICAL'}")
        lines.append("")
    
    return lines

def generate_numeric_analysis(df):
    """Generate numeric feature analysis with domain checks."""
    lines = [
        "## 4. Numeric Features Analysis",
        ""
    ]
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    if len(numeric_cols) == 0:
        lines.append("*No numeric columns found*")
        return lines
    
    # Key features to analyze in detail
    key_features = {
        'service_count': 'Service Count',
        'total_cost': 'Total Cost (€)',
        'Mileage_service': 'Mileage (km)',
        'age_years': 'Age (years)',
        'engine_health_score': 'Engine Health Score',
        'overall_component_health': 'Overall Health Score',
        'maintenance_risk_score': 'Risk Score',
        'will_fail_30d': 'Failure 30d (target)',
        'will_fail_60d': 'Failure 60d (target)',
        'will_fail_90d': 'Failure 90d (target)',
    }
    
    for col_name, display_name in key_features.items():
        if col_name not in df.columns:
            continue
        
        lines.append(f"### {display_name}")
        lines.append("")
        
        series = df[col_name].dropna()
        if len(series) == 0:
            lines.append("*All values are null*")
            lines.append("")
            continue
        
        desc = safe_describe(series)
        
        if desc is None:
            lines.append("*Unable to compute statistics*")
            lines.append("")
            continue
        
        lines.append("| Statistic | Value |")
        lines.append("|-----------|-------|")
        lines.append(f"| Count | {desc['count']:,.0f} |")
        lines.append(f"| Mean | {desc['mean']:,.2f} |")
        lines.append(f"| Std | {desc['std']:,.2f} |")
        lines.append(f"| Min | {desc['min']:,.2f} |")
        lines.append(f"| 1% | {desc['1%']:,.2f} |")
        lines.append(f"| 5% | {desc['5%']:,.2f} |")
        lines.append(f"| 25% | {desc['25%']:,.2f} |")
        lines.append(f"| 50% (Median) | {desc['50%']:,.2f} |")
        lines.append(f"| 75% | {desc['75%']:,.2f} |")
        lines.append(f"| 95% | {desc['95%']:,.2f} |")
        lines.append(f"| 99% | {desc['99%']:,.2f} |")
        lines.append(f"| Max | {desc['max']:,.2f} |")
        lines.append("")
        
        # Domain-specific checks
        issues = []
        
        if col_name == 'Mileage_service':
            if series.max() > DOMAIN_CHECKS['mileage_max_reasonable']:
                issues.append(f"⚠️ Max mileage ({series.max():,.0f} km) exceeds reasonable limit")
            if (series < 0).any():
                issues.append(f"🔴 Negative mileage detected: {(series < 0).sum():,} records")
        
        elif col_name == 'total_cost':
            if series.max() > DOMAIN_CHECKS['cost_max_reasonable']:
                issues.append(f"⚠️ Max cost (€{series.max():,.2f}) exceeds reasonable limit")
            if (series < 0).any():
                issues.append(f"🔴 Negative costs detected: {(series < 0).sum():,} records")
        
        elif col_name == 'age_years':
            if series.max() > DOMAIN_CHECKS['age_max_reasonable']:
                issues.append(f"⚠️ Max age ({series.max():.1f} years) exceeds reasonable limit")
            if (series < 0).any():
                issues.append(f"🔴 Negative age detected: {(series < 0).sum():,} records")
        
        elif col_name == 'service_count':
            if series.max() > DOMAIN_CHECKS['service_count_max_reasonable']:
                issues.append(f"⚠️ Max service count ({series.max():.0f}) is unusually high")
            if (series < 1).any():
                issues.append(f"🔴 Service count < 1 detected: {(series < 1).sum():,} records")
        
        elif 'health_score' in col_name:
            min_val, max_val = DOMAIN_CHECKS['health_score_range']
            if series.min() < min_val or series.max() > max_val:
                issues.append(f"🔴 Values outside valid range [{min_val}, {max_val}]")
        
        elif 'risk_score' in col_name:
            if series.max() > DOMAIN_CHECKS['risk_score_max']:
                issues.append(f"⚠️ Risk score exceeds expected maximum ({series.max():.1f})")
        
        # Outlier detection
        n_outliers, lower, upper = detect_outliers_iqr(series)
        if n_outliers > 0:
            outlier_pct = (n_outliers / len(series)) * 100
            if outlier_pct > 5:
                issues.append(f"⚠️ {n_outliers:,} outliers ({outlier_pct:.1f}%) detected (IQR method)")
        
        # Zero inflation check
        zero_count = (series == 0).sum()
        if zero_count > len(series) * 0.5:
            issues.append(f"⚠️ High zero inflation: {zero_count:,} zeros ({zero_count/len(series)*100:.1f}%)")
        
        if issues:
            lines.append("**Quality Issues:**")
            for issue in issues:
                lines.append(f"- {issue}")
            lines.append("")
        else:
            lines.append("**Quality:** ✅ No issues detected")
            lines.append("")
    
    return lines

def generate_categorical_analysis(df):
    """Generate categorical feature analysis."""
    lines = [
        "## 5. Categorical Features Analysis",
        ""
    ]
    
    cat_cols = df.select_dtypes(include=['object', 'category']).columns
    
    if len(cat_cols) == 0:
        lines.append("*No categorical columns found*")
        return lines
    
    key_cats = ['priority_flag', 'service_recency', 'mileage_category', 
                'cost_category', 'usage_intensity', 'age_category']
    
    for col in key_cats:
        if col not in df.columns:
            continue
        
        lines.append(f"### {col}")
        lines.append("")
        
        value_counts = df[col].value_counts(dropna=False)
        total = len(df)
        
        lines.append("| Value | Count | % |")
        lines.append("|-------|-------|---|")
        
        for val, count in value_counts.items():
            pct = (count / total) * 100
            val_str = str(val) if pd.notna(val) else "*NULL*"
            lines.append(f"| {val_str} | {count:,} | {pct:.1f}% |")
        
        lines.append("")
        
        # Check for imbalance
        if len(value_counts) > 1:
            max_pct = (value_counts.iloc[0] / total) * 100
            if max_pct > 90:
                lines.append(f"⚠️ **Severe imbalance:** {value_counts.index[0]} dominates ({max_pct:.1f}%)")
                lines.append("")
    
    return lines

def generate_date_analysis(df):
    """Generate date column analysis."""
    lines = [
        "## 6. Date Features Analysis",
        ""
    ]
    
    date_cols = []
    for col in df.columns:
        if 'date' in col.lower() or df[col].dtype == 'datetime64[ns]':
            date_cols.append(col)
    
    if not date_cols:
        lines.append("*No date columns found*")
        return lines
    
    for col in date_cols:
        lines.append(f"### {col}")
        lines.append("")
        
        issues, min_date, max_date = check_date_validity(df[col], col)
        
        lines.append(f"- **Min date:** {min_date}")
        lines.append(f"- **Max date:** {max_date}")
        lines.append(f"- **Null count:** {df[col].isna().sum():,}")
        lines.append("")
        
        if issues:
            lines.append("**Issues:**")
            for issue in issues:
                lines.append(f"- {issue}")
            lines.append("")
        else:
            lines.append("**Quality:** ✅ All dates within valid range")
            lines.append("")
    
    return lines

def generate_target_analysis(df):
    """Generate target variable analysis (for datasets with labels)."""
    target_cols = ['will_fail_30d', 'will_fail_60d', 'will_fail_90d', 
                   'failure_rate', 'total_failures']
    
    has_targets = any(col in df.columns for col in target_cols)
    
    if not has_targets:
        return []
    
    lines = [
        "## 7. Target Variable Analysis",
        ""
    ]
    
    # Binary targets (30/60/90 day)
    for horizon in [30, 60, 90]:
        target_col = f'will_fail_{horizon}d'
        censor_col = f'is_censored_{horizon}d'
        
        if target_col not in df.columns:
            continue
        
        lines.append(f"### {horizon}-Day Failure Prediction")
        lines.append("")
        
        # Get non-censored data
        if censor_col in df.columns:
            uncensored = df[df[censor_col] == 0]
            censored_count = (df[censor_col] == 1).sum()
            lines.append(f"- **Censored:** {censored_count:,} ({censored_count/len(df)*100:.1f}%)")
        else:
            uncensored = df
        
        target = uncensored[target_col].dropna()
        
        if len(target) == 0:
            lines.append("*All values null or censored*")
            lines.append("")
            continue
        
        pos = (target == 1).sum()
        neg = (target == 0).sum()
        total = len(target)
        
        lines.append(f"- **Usable samples:** {total:,}")
        lines.append(f"- **Failures (1):** {pos:,} ({pos/total*100:.1f}%)")
        lines.append(f"- **No failure (0):** {neg:,} ({neg/total*100:.1f}%)")
        lines.append(f"- **Class ratio:** {neg/pos:.1f}:1 (neg:pos)")
        lines.append("")
        
        # Imbalance check
        minority_pct = min(pos, neg) / total * 100
        if minority_pct < 5:
            lines.append(f"🔴 **Severe imbalance:** Minority class is {minority_pct:.1f}%")
        elif minority_pct < 20:
            lines.append(f"⚠️ **Moderate imbalance:** Minority class is {minority_pct:.1f}%")
        else:
            lines.append(f"✅ **Balanced:** Minority class is {minority_pct:.1f}%")
        lines.append("")
    
    # Aggregate target (failure_rate)
    if 'failure_rate' in df.columns:
        lines.append("### Failure Rate (Aggregate)")
        lines.append("")
        
        rate = df['failure_rate'].dropna()
        if len(rate) > 0:
            desc = safe_describe(rate)
            lines.append(f"- **Mean:** {desc['mean']:.1%}")
            lines.append(f"- **Median:** {desc['50%']:.1%}")
            lines.append(f"- **Min:** {desc['min']:.1%}")
            lines.append(f"- **Max:** {desc['max']:.1%}")
            lines.append("")
    
    return lines

def generate_correlation_analysis(df):
    """Generate correlation analysis."""
    lines = [
        "## 8. Feature Correlation Analysis",
        ""
    ]
    
    high_corr = calculate_correlation_issues(df, threshold=0.95)
    
    if not high_corr:
        lines.append("✅ **No severe multicollinearity detected** (threshold: 0.95)")
        lines.append("")
        return lines
    
    lines.append(f"⚠️ **Found {len(high_corr)} highly correlated feature pairs** (|r| > 0.95)")
    lines.append("")
    lines.append("| Feature 1 | Feature 2 | Correlation |")
    lines.append("|-----------|-----------|-------------|")
    
    for feat1, feat2, corr in sorted(high_corr, key=lambda x: x[2], reverse=True):
        lines.append(f"| `{feat1}` | `{feat2}` | {corr:.3f} |")
    
    lines.append("")
    lines.append("**Recommendation:** Consider removing redundant features before modeling.")
    lines.append("")
    
    return lines

def generate_data_integrity_checks(df, dataset_name):
    """Generate dataset-specific integrity checks."""
    lines = [
        "## 9. Data Integrity Checks",
        ""
    ]
    
    checks_passed = []
    checks_failed = []
    
    # Check 1: VIN uniqueness (for vehicle-level data)
    if 'VIN' in df.columns and 'vehicle' in dataset_name.lower():
        vin_unique = df['VIN'].nunique() == len(df)
        if vin_unique:
            checks_passed.append("✅ VIN uniqueness (vehicle-level data)")
        else:
            dups = len(df) - df['VIN'].nunique()
            checks_failed.append(f"🔴 VIN duplicates: {dups:,} duplicate rows")
    
    # Check 2: Cost consistency
    if 'total_cost' in df.columns and 'Amount_mean' in df.columns and 'service_count' in df.columns:
        # total_cost should be approximately Amount_mean * service_count
        estimated = df['Amount_mean'] * df['service_count']
        diff = (df['total_cost'] - estimated).abs()
        max_diff = diff.max()
        if max_diff < 1:  # within €1
            checks_passed.append("✅ Cost aggregation consistency")
        else:
            checks_failed.append(f"⚠️ Cost inconsistency: max diff €{max_diff:.2f}")
    
    # Check 3: Health score ranges
    health_cols = [c for c in df.columns if 'health_score' in c]
    all_valid = True
    for col in health_cols:
        if df[col].dropna().between(0, 10).all():
            continue
        else:
            all_valid = False
            checks_failed.append(f"🔴 {col}: values outside [0,10]")
    if all_valid and health_cols:
        checks_passed.append("✅ Health scores within valid range [0-10]")
    
    # Check 4: Target censoring (for time-series data)
    if 'is_censored_30d' in df.columns:
        for h in [30, 60, 90]:
            target = f'will_fail_{h}d'
            censor = f'is_censored_{h}d'
            if target in df.columns and censor in df.columns:
                # Censored rows should have NaN targets
                censored_rows = df[df[censor] == 1]
                has_nan = censored_rows[target].isna().all()
                if has_nan:
                    checks_passed.append(f"✅ {h}d target: censored rows properly marked as NaN")
                else:
                    non_nan = (~censored_rows[target].isna()).sum()
                    checks_failed.append(f"🔴 {h}d target: {non_nan} censored rows have non-NaN values")
    
    # Check 5: Future dates (beyond reasonable scheduling window)
    date_cols = [c for c in df.columns if 'date' in c.lower()]
    future_found = False
    today = pd.Timestamp.now()
    max_future = today + pd.Timedelta(days=90)
    
    for col in date_cols:
        try:
            dates = pd.to_datetime(df[col], errors='coerce')
            far_future = dates[dates > max_future]
            if len(far_future) > 0:
                future_found = True
                checks_failed.append(f"⚠️ {col}: {len(far_future):,} dates beyond reasonable scheduling window")
        except:
            pass
    if not future_found and date_cols:
        checks_passed.append("✅ No unreasonable future dates detected")
    
    # Output
    if checks_passed:
        lines.append("### Passed Checks")
        lines.append("")
        for check in checks_passed:
            lines.append(f"- {check}")
        lines.append("")
    
    if checks_failed:
        lines.append("### Failed Checks")
        lines.append("")
        for check in checks_failed:
            lines.append(f"- {check}")
        lines.append("")
    
    if not checks_failed:
        lines.append("✅ **All integrity checks passed**")
        lines.append("")
    
    return lines

def generate_recommendations(df, dataset_name):
    """Generate actionable recommendations."""
    lines = [
        "## 10. Recommendations",
        ""
    ]
    
    recommendations = []
    
    # Check for missing data issues
    missing_pct = (df.isna().sum().sum() / df.size) * 100
    if missing_pct > 5:
        recommendations.append("🔧 **High missing data:** Consider imputation strategies or feature removal")
    
    # Check for imbalanced targets
    if 'will_fail_30d' in df.columns:
        target = df[df.get('is_censored_30d', 0) == 0]['will_fail_30d'].dropna()
        if len(target) > 0:
            pos_pct = (target == 1).sum() / len(target) * 100
            if pos_pct < 10:
                recommendations.append("🔧 **Severe class imbalance:** Use SMOTE, class weights, or stratified sampling")
    
    # Check for high cardinality categoricals
    cat_cols = df.select_dtypes(include=['object', 'category']).columns
    for col in cat_cols:
        unique_pct = (df[col].nunique() / len(df)) * 100
        if unique_pct > 50:
            recommendations.append(f"🔧 **{col}:** High cardinality ({unique_pct:.0f}%) - consider encoding or grouping")
    
    # Check for outliers in key features
    if 'total_cost' in df.columns:
        n_outliers, _, _ = detect_outliers_iqr(df['total_cost'].dropna())
        if n_outliers > len(df) * 0.1:
            recommendations.append("🔧 **Total cost outliers:** Consider winsorizing or log transformation")
    
    # Check for date issues
    date_cols = [c for c in df.columns if 'date' in c.lower()]
    for col in date_cols:
        try:
            dates = pd.to_datetime(df[col], errors='coerce')
            ancient = dates[dates < '2000-01-01']
            if len(ancient) > 0:
                recommendations.append(f"🔧 **{col}:** Contains ancient dates - verify or filter")
        except:
            pass
    
    # Dataset-specific recommendations
    if 'timeseries' in dataset_name.lower():
        recommendations.append("🔧 **Time-series data:** Use GroupKFold or time-based splits (not random)")
        recommendations.append("🔧 **Censoring:** Always filter `is_censored_*d == 0` before training")
    
    if 'combined_features' in dataset_name.lower():
        recommendations.append("🔧 **No target:** This is for EDA/dashboards - use merged_target or timeseries for ML")
    
    if recommendations:
        for rec in recommendations:
            lines.append(f"- {rec}")
    else:
        lines.append("✅ **No critical issues detected** - dataset is production-ready")
    
    lines.append("")
    return lines

def generate_summary(df, dataset_name):
    """Generate executive summary."""
    lines = [
        "## Executive Summary",
        ""
    ]
    
    # Calculate overall health score
    health_score = 100
    issues = []
    
    # Missing data penalty
    missing_pct = (df.isna().sum().sum() / df.size) * 100
    if missing_pct > 10:
        health_score -= 15
        issues.append(f"High missing data ({missing_pct:.1f}%)")
    elif missing_pct > 5:
        health_score -= 5
    
    # Duplicate penalty
    if 'VIN' in df.columns:
        dup_count = df.duplicated(subset=['VIN']).sum()
        if dup_count > 0:
            health_score -= 20
            issues.append(f"VIN duplicates ({dup_count:,})")
    
    # Date issues
    date_cols = [c for c in df.columns if 'date' in c.lower()]
    for col in date_cols:
        try:
            dates = pd.to_datetime(df[col], errors='coerce')
            ancient = dates[dates < '2000-01-01']
            if len(ancient) > len(df) * 0.01:
                health_score -= 10
                issues.append(f"Ancient dates in {col}")
        except:
            pass
    
    # Determine status
    if health_score >= 90:
        status = "🟢 EXCELLENT"
        status_text = "Production-ready"
    elif health_score >= 75:
        status = "🟡 GOOD"
        status_text = "Minor issues, usable"
    elif health_score >= 60:
        status = "🟠 FAIR"
        status_text = "Needs attention"
    else:
        status = "🔴 POOR"
        status_text = "Critical issues"
    
    lines.append(f"**Status:** {status} ({health_score}/100)")
    lines.append(f"**Assessment:** {status_text}")
    lines.append("")
    
    if issues:
        lines.append("**Key Issues:**")
        for issue in issues:
            lines.append(f"- {issue}")
    else:
        lines.append("**No critical issues detected**")
    
    lines.append("")
    lines.append("---")
    lines.append("")
    
    return lines

# ============================================================================
# MAIN REPORT GENERATOR
# ============================================================================

def generate_report(filepath, dataset_name, output_path):
    """Generate complete DQ report for a dataset."""
    print(f"\n{'='*80}")
    print(f"Generating report for: {dataset_name}")
    print(f"{'='*80}\n")
    
    # Load data
    df, error = load_data(filepath)
    if df is None:
        print(f"❌ Failed to load {dataset_name}: {error}")
        return False
    
    print(f"✅ Loaded: {len(df):,} rows × {len(df.columns)} columns")
    
    # Generate report sections
    report_lines = []
    
    report_lines.extend(generate_header(dataset_name, df))
    report_lines.extend(generate_summary(df, dataset_name))
    report_lines.extend(generate_overview(df))
    report_lines.extend(generate_missing_analysis(df))
    report_lines.extend(generate_duplicate_analysis(df))
    report_lines.extend(generate_numeric_analysis(df))
    report_lines.extend(generate_categorical_analysis(df))
    report_lines.extend(generate_date_analysis(df))
    report_lines.extend(generate_target_analysis(df))
    report_lines.extend(generate_correlation_analysis(df))
    report_lines.extend(generate_data_integrity_checks(df, dataset_name))
    report_lines.extend(generate_recommendations(df, dataset_name))
    
    # Add footer
    report_lines.append("---")
    report_lines.append("")
    report_lines.append(f"**Report generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    report_lines.append(f"**Generator:** `generate_dq_reports.py`  ")
    
    # Write to file
    report_text = '\n'.join(report_lines)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    print(f"✅ Report saved: {output_path}")
    return True

# ============================================================================
# MAIN
# ============================================================================

def main():
    print("\n" + "="*80)
    print("DATA QUALITY REPORT GENERATOR")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    reports_generated = 0
    
    # Generate reports for each dataset
    datasets = [
        ('timeseries_labeled', 'Time-Series Labeled (Line-Item Level)')
    
    ]
    for key, name in datasets:
        filepath = INPUT_FILES[key]
        output_name = f"dq_report_{key}.md"
        output_path = OUTPUT_DIR / output_name
        
        try:
            success = generate_report(filepath, name, output_path)
            if success:
                reports_generated += 1
        except Exception as e:
            print(f"❌ Error generating report for {name}: {e}")
            import traceback
            traceback.print_exc()
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Reports generated: {reports_generated}/3")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()