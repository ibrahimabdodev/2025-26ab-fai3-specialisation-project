"""
Service Data Cleaning Script
Cleans archived service data for DAF Truck Predictive Maintenance project
"""
import pandas as pd
import numpy as np
from datetime import datetime
import os

# Configuration
INPUT_FILE = 'D:\extracted_data\connected_trucks_service_data.csv'  # UPDATE THIS
OUTPUT_DIR = 'D:\cleaned_data'
SAVE_CLEANED = True
SAVE_QUALITY_REPORT = True

class ServiceDataCleaner:
    """Clean and prepare service data for modeling."""
    
    def __init__(self, input_file):
        self.input_file = input_file
        self.df = None
        self.df_clean = None
        self.cleaning_report = {}
        
    def load_data(self):
        """Load service data."""
        print("="*70)
        print("LOADING DATA")
        print("="*70)
        
        if self.input_file.endswith('.csv'):
            self.df = pd.read_csv(self.input_file, low_memory=False)
        elif self.input_file.endswith('.parquet'):
            self.df = pd.read_parquet(self.input_file)
        else:
            raise ValueError("File must be CSV or Parquet")
        
        print(f"Loaded {len(self.df):,} records")
        print(f"Columns: {len(self.df.columns)}")
        print(f"Memory usage: {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        self.cleaning_report['original_records'] = len(self.df)
        self.cleaning_report['original_columns'] = len(self.df.columns)
        
    def explore_data(self):
        """Initial data exploration."""
        print("\n" + "="*70)
        print("DATA EXPLORATION")
        print("="*70)
        
        print("\nColumn Names:")
        for i, col in enumerate(self.df.columns, 1):
            print(f"  {i}. {col}")
        
        print("\nData Types:")
        print(self.df.dtypes.value_counts())
        
        print("\nFirst 3 rows:")
        print(self.df.head(3))
        
        print("\nBasic Statistics:")
        print(self.df.describe())
        
        # Missing values
        print("\nMissing Values:")
        missing = self.df.isnull().sum()
        missing_pct = (missing / len(self.df) * 100).round(2)
        missing_df = pd.DataFrame({
            'Missing_Count': missing,
            'Missing_Percent': missing_pct
        }).sort_values('Missing_Count', ascending=False)
        print(missing_df[missing_df['Missing_Count'] > 0])
        
        self.cleaning_report['missing_values'] = missing_df.to_dict()
        
    def handle_duplicates(self):
        """Identify and remove duplicates."""
        print("\n" + "="*70)
        print("HANDLING DUPLICATES")
        print("="*70)
        
        # Check for exact duplicates
        duplicates = self.df.duplicated().sum()
        print(f"Exact duplicate rows: {duplicates:,}")
        
        if duplicates > 0:
            print(f"Removing {duplicates:,} duplicate rows...")
            self.df = self.df.drop_duplicates()
        
        # Check for duplicates on key columns (if they exist)
        key_columns = []
        for col in ['No_', 'Document No_', 'Line No_', 'VIN', 'Vehicle No_']:
            if col in self.df.columns:
                key_columns.append(col)
        
        if key_columns:
            key_duplicates = self.df.duplicated(subset=key_columns).sum()
            print(f"Duplicates on key columns {key_columns}: {key_duplicates:,}")
        
        self.cleaning_report['duplicates_removed'] = duplicates
        
    def clean_data_types(self):
        """Convert columns to appropriate data types."""
        print("\n" + "="*70)
        print("CLEANING DATA TYPES")
        print("="*70)
        
        # Date columns
        date_columns = []
        for col in self.df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                date_columns.append(col)
        
        print(f"\nConverting {len(date_columns)} date columns...")
        for col in date_columns:
            try:
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                print(f"  ✓ {col}")
            except Exception as e:
                print(f"  ✗ {col}: {e}")
        
        # Numeric columns
        numeric_columns = []
        for col in self.df.columns:
            if any(x in col.lower() for x in ['amount', 'quantity', 'price', 'cost', 'total']):
                numeric_columns.append(col)
        
        print(f"\nConverting {len(numeric_columns)} numeric columns...")
        for col in numeric_columns:
            try:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                print(f"  ✓ {col}")
            except Exception as e:
                print(f"  ✗ {col}: {e}")
        
        # String columns - strip whitespace
        string_columns = self.df.select_dtypes(include=['object']).columns
        print(f"\nCleaning {len(string_columns)} string columns...")
        for col in string_columns:
            try:
                self.df[col] = self.df[col].str.strip()
            except:
                pass
        
    def handle_missing_values(self):
        """Handle missing values based on column type."""
        print("\n" + "="*70)
        print("HANDLING MISSING VALUES")
        print("="*70)
        
        # Strategy: Keep missing for now, document them
        # We'll handle during feature engineering
        
        missing_summary = {}
        for col in self.df.columns:
            missing_count = self.df[col].isnull().sum()
            missing_pct = (missing_count / len(self.df) * 100)
            
            if missing_count > 0:
                missing_summary[col] = {
                    'count': missing_count,
                    'percent': round(missing_pct, 2)
                }
        
        print(f"\nColumns with missing values: {len(missing_summary)}")
        for col, stats in sorted(missing_summary.items(), key=lambda x: x[1]['percent'], reverse=True)[:10]:
            print(f"  {col}: {stats['percent']}% ({stats['count']:,} records)")
        
        # Drop columns with >95% missing
        high_missing = [col for col, stats in missing_summary.items() if stats['percent'] > 95]
        if high_missing:
            print(f"\nDropping {len(high_missing)} columns with >95% missing:")
            for col in high_missing:
                print(f"  - {col}")
            self.df = self.df.drop(columns=high_missing)
        
        self.cleaning_report['high_missing_dropped'] = high_missing
        
    def handle_outliers(self):
        """Identify outliers in numeric columns."""
        print("\n" + "="*70)
        print("IDENTIFYING OUTLIERS")
        print("="*70)
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        
        outlier_summary = {}
        for col in numeric_cols:
            # Use IQR method
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - 3 * IQR
            upper_bound = Q3 + 3 * IQR
            
            outliers = ((self.df[col] < lower_bound) | (self.df[col] > upper_bound)).sum()
            
            if outliers > 0:
                outlier_pct = (outliers / len(self.df) * 100)
                outlier_summary[col] = {
                    'count': outliers,
                    'percent': round(outlier_pct, 2),
                    'lower_bound': lower_bound,
                    'upper_bound': upper_bound
                }
        
        print(f"\nColumns with outliers (>3 IQR): {len(outlier_summary)}")
        for col, stats in sorted(outlier_summary.items(), key=lambda x: x[1]['percent'], reverse=True)[:10]:
            print(f"  {col}: {stats['percent']}% ({stats['count']:,} outliers)")
        
        # Note: Not removing outliers yet - keep for modeling decision
        self.cleaning_report['outliers_detected'] = outlier_summary
        
    def create_features(self):
        """Create basic derived features."""
        print("\n" + "="*70)
        print("CREATING FEATURES")
        print("="*70)
        
        features_created = []
        
        # If we have date columns, create time-based features
        date_cols = self.df.select_dtypes(include=['datetime64']).columns
        for col in date_cols:
            try:
                self.df[f'{col}_year'] = self.df[col].dt.year
                self.df[f'{col}_month'] = self.df[col].dt.month
                self.df[f'{col}_day_of_week'] = self.df[col].dt.dayofweek
                features_created.extend([f'{col}_year', f'{col}_month', f'{col}_day_of_week'])
                print(f"  ✓ Created time features from {col}")
            except:
                pass
        
        # If we have VIN, extract model info
        if 'Vehicle No_' in self.df.columns or 'VIN' in self.df.columns:
            vin_col = 'Vehicle No_' if 'Vehicle No_' in self.df.columns else 'VIN'
            try:
                # DAF VIN structure: positions give model info
                self.df['VIN_manufacturer'] = self.df[vin_col].str[:3]
                self.df['VIN_model'] = self.df[vin_col].str[3:7]
                features_created.extend(['VIN_manufacturer', 'VIN_model'])
                print(f"  ✓ Created VIN-based features")
            except:
                pass
        
        print(f"\nTotal features created: {len(features_created)}")
        self.cleaning_report['features_created'] = features_created
        
    def validate_data(self):
        """Final data validation."""
        print("\n" + "="*70)
        print("DATA VALIDATION")
        print("="*70)
        
        issues = []
        
        # Check for all-null columns
        null_cols = self.df.columns[self.df.isnull().all()].tolist()
        if null_cols:
            print(f"⚠ Found {len(null_cols)} all-null columns")
            issues.append(f"All-null columns: {null_cols}")
            self.df = self.df.drop(columns=null_cols)
        
        # Check for constant columns
        constant_cols = [col for col in self.df.columns if self.df[col].nunique() == 1]
        if constant_cols:
            print(f"⚠ Found {len(constant_cols)} constant columns")
            issues.append(f"Constant columns: {constant_cols}")
        
        # Check data types
        print(f"\n✓ Final column count: {len(self.df.columns)}")
        print(f"✓ Final record count: {len(self.df):,}")
        print(f"✓ Final memory usage: {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        self.cleaning_report['validation_issues'] = issues
        
    def generate_report(self):
        """Generate data quality report."""
        print("\n" + "="*70)
        print("GENERATING QUALITY REPORT")
        print("="*70)
        
        report = []
        report.append("# Service Data Cleaning Report\n")
        report.append(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report.append(f"**Input File:** {self.input_file}\n")
        
        report.append("\n## Summary\n")
        report.append(f"- Original Records: {self.cleaning_report['original_records']:,}\n")
        report.append(f"- Final Records: {len(self.df):,}\n")
        report.append(f"- Records Removed: {self.cleaning_report['original_records'] - len(self.df):,}\n")
        report.append(f"- Original Columns: {self.cleaning_report['original_columns']}\n")
        report.append(f"- Final Columns: {len(self.df.columns)}\n")
        
        report.append("\n## Data Quality\n")
        report.append(f"- Duplicates Removed: {self.cleaning_report.get('duplicates_removed', 0):,}\n")
        report.append(f"- High-Missing Columns Dropped: {len(self.cleaning_report.get('high_missing_dropped', []))}\n")
        report.append(f"- Features Created: {len(self.cleaning_report.get('features_created', []))}\n")
        
        report.append("\n## Column Summary\n")
        report.append(f"```\n{self.df.dtypes.to_string()}\n```\n")
        
        report.append("\n## Missing Values (Top 10)\n")
        missing = self.df.isnull().sum()
        missing_pct = (missing / len(self.df) * 100).round(2)
        missing_df = pd.DataFrame({
            'Count': missing,
            'Percent': missing_pct
        }).sort_values('Count', ascending=False).head(10)
        report.append(f"```\n{missing_df.to_string()}\n```\n")
        
        report.append("\n## Numeric Columns Statistics\n")
        report.append(f"```\n{self.df.describe().to_string()}\n```\n")
        
        return ''.join(report)
        
    def save_outputs(self):
        """Save cleaned data and report."""
        print("\n" + "="*70)
        print("SAVING OUTPUTS")
        print("="*70)
        
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save cleaned data
        if SAVE_CLEANED:            
            # Also save CSV for easy viewing
            csv_file = f"{OUTPUT_DIR}/service_data_cleaned_{timestamp}.csv"
            self.df.to_csv(csv_file, index=False)
            print(f"✓ CSV version saved: {csv_file}")
        
        # Save quality report
        if SAVE_QUALITY_REPORT:
            report = self.generate_report()
            report_file = f"{OUTPUT_DIR}/service_data_quality_report_{timestamp}.md"
            with open(report_file, 'w') as f:
                f.write(report)
            print(f"✓ Quality report saved: {report_file}")
        
    def clean(self):
        """Run complete cleaning pipeline."""
        print("\n" + "="*70)
        print("SERVICE DATA CLEANING PIPELINE")
        print("="*70)
        print()
        
        self.load_data()
        self.explore_data()
        self.handle_duplicates()
        self.clean_data_types()
        self.handle_missing_values()
        self.handle_outliers()
        self.create_features()
        self.validate_data()
        self.save_outputs()
        
        print("\n" + "="*70)
        print("✓ CLEANING COMPLETE")
        print("="*70)
        print(f"Final dataset: {len(self.df):,} rows × {len(self.df.columns)} columns")
        
        return self.df


def main():
    """Main execution."""
    print("="*70)
    print("DAF TRUCK PREDICTIVE MAINTENANCE")
    print("Service Data Cleaning Script")
    print("="*70)
    print()
    
    # Update INPUT_FILE path above before running!
    if INPUT_FILE == 'path/to/your/archived_service_data.csv':
        print("⚠️  Please update INPUT_FILE at the top of the script!")
        print("   Set it to your actual service data file path.")
        return
    
    cleaner = ServiceDataCleaner(INPUT_FILE)
    df_clean = cleaner.clean()
    
    print("\n✓ All done! Check the outputs folder for results.")


if __name__ == "__main__":
    main()