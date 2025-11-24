"""
Feature Engineering for Vehicle Predictive Maintenance

This script transforms vehicle telematics data into predictive features
for identifying trucks requiring maintenance in upcoming days/weeks/months.

Input: vehicle_data_labeled.csv
Output: vehicle_data_with_features.csv
"""

import pandas as pd
import numpy as np
from scipy.stats import linregress
import warnings
warnings.filterwarnings('ignore')

def clean_outliers_and_invalid_data(df):
    """
    Additional data cleaning step.
    Remove outliers and invalid values that break feature engineering.
    """
    print("\n" + "="*80)
    print("ADDITIONAL DATA CLEANING (Outlier Removal)")
    print("="*80)
    
    original_len = len(df)
    
    # 1. FIX WEIGHT ISSUES (4,437 bad rows)
    print("  [1/6] Fixing weight outliers...")
    # Remove weights outside realistic truck range
    df = df[(df['Gemiddelde_Gewicht_t'] >= 1) & (df['Gemiddelde_Gewicht_t'] <= 40)]
    weight_removed = original_len - len(df)
    print(f"        Removed {weight_removed} rows with invalid weights")
    
    # 2. FIX FUEL CONSUMPTION OUTLIERS
    print("  [2/6] Fixing fuel consumption outliers...")
    # Remove impossible fuel values
    df = df[(df['Verbruik_l_100km'] >= 0) & (df['Verbruik_l_100km'] <= 50)]
    fuel_removed = original_len - weight_removed - len(df)
    print(f"        Removed {fuel_removed} rows with invalid fuel consumption")
    
    # 3. FIX INVALID PERCENTAGES (778 bad rows)
    print("  [3/6] Fixing percentage outliers...")
    percentage_cols = ['Duur_Stationair_Percent', 'Duur_Abrupt_Remmen_Percent',
                       'Duur_Zwaar_Gaspedaalgebruik_Percent', 'Stationair_PTO_Percent',
                       'Stationair_Zonder_PTO_Percent']
    
    for col in percentage_cols:
        if col in df.columns:
            # Clip percentages to 0-100 range
            df[col] = df[col].clip(0, 100)
    print(f"        Fixed invalid percentages (clipped to 0-100)")
    
    # 4. REMOVE ROWS WITH CRITICAL MISSING VALUES
    print("  [4/6] Removing rows with critical missing values...")
    critical_cols = ['Verbruik_l_100km', 'Afstand_km', 'Gemiddelde_Snelheid_kmh', 
                     'Gemiddelde_Gewicht_t', 'VIN']
    before_dropna = len(df)
    df = df.dropna(subset=critical_cols)
    dropna_removed = before_dropna - len(df)
    print(f"        Removed {dropna_removed} rows with missing critical values")
    
    # 5. REMOVE ZERO DISTANCE WITH FUEL CONSUMPTION
    print("  [5/6] Fixing impossible combinations...")
    # If distance = 0 but fuel consumed, it's sensor error
    before_logic = len(df)
    df = df[~((df['Afstand_km'] == 0) & (df['Verbruik_l_100km'] > 0))]
    logic_removed = before_logic - len(df)
    print(f"        Removed {logic_removed} rows with distance=0 but fuel>0")
    
    # 6. REMOVE SPEED OUTLIERS
    print("  [6/6] Fixing speed outliers...")
    # Trucks shouldn't go >120 km/h
    before_speed = len(df)
    df = df[(df['Gemiddelde_Snelheid_kmh'] >= 0) & (df['Gemiddelde_Snelheid_kmh'] <= 120)]
    df = df[(df['Max_Snelheid_kmh'] >= 0) & (df['Max_Snelheid_kmh'] <= 130)]
    speed_removed = before_speed - len(df)
    print(f"        Removed {speed_removed} rows with invalid speeds")
    
    total_removed = original_len - len(df)
    removal_pct = (total_removed / original_len) * 100
    
    print("\n" + "="*80)
    print(f"CLEANING SUMMARY:")
    print(f"  Original rows: {original_len:,}")
    print(f"  Final rows: {len(df):,}")
    print(f"  Removed: {total_removed:,} ({removal_pct:.1f}%)")
    print("="*80)
    
    return df

def load_and_prepare_data(filepath):
    """
    Load and prepare vehicle telematics data.
    
    Parameters:
    -----------
    filepath : str
        Path to CSV file
        
    Returns:
    --------
    pd.DataFrame
        Prepared dataframe
    """
    print("Loading data...")
    df = pd.read_csv(filepath)
    
    # Convert date
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Sort by vehicle and date (CRITICAL for time series)
    df = df.sort_values(['VIN', 'Date'])
    
    # Additional cleaning to remove outliers
    df = clean_outliers_and_invalid_data(df)
    
    # THEN do the existing zero handling
    df['Gemiddelde_Snelheid_kmh'] = df['Gemiddelde_Snelheid_kmh'].replace(0, 1)
    fleet_median_weight = df['Gemiddelde_Gewicht_t'].median()
    df['Gemiddelde_Gewicht_t'] = df['Gemiddelde_Gewicht_t'].fillna(fleet_median_weight)
    
    print(f"✓ Loaded: {len(df)} rows, {len(df['VIN'].unique())} vehicles")
    return df

def calculate_linear_trend(series, window=30, min_periods=10):
    """Calculate linear regression slope over rolling window."""
    def compute_slope(x):
        if len(x) < min_periods:
            return np.nan
        try:
            slope, _, _, _, _ = linregress(range(len(x)), x)
            return slope
        except:
            return np.nan
    
    return series.rolling(window=window, min_periods=min_periods).apply(compute_slope, raw=False)

# DEGRADATION TRENDS (10 features)

def add_degradation_features(df):
    """Add features detecting performance degradation over time."""
    print("\n[CATEGORY A] Degradation Trends (10 features)")
    
    # A1. Fuel Trend
    print("  [1/10] fuel_trend_30d")
    df['fuel_trend_30d'] = df.groupby('VIN')['Verbruik_l_100km'].transform(
        lambda x: calculate_linear_trend(x, 30, 10)
    )
    
    # A2. Fuel Volatility
    print("  [2/10] fuel_volatility_30d")
    df['fuel_volatility_30d'] = df.groupby('VIN')['Verbruik_l_100km'].transform(
        lambda x: x.rolling(30, min_periods=10).std()
    )
    
    # A3. Weight-Adjusted Fuel Trend
    print("  [3/10] weight_adjusted_fuel_trend")
    df['fuel_per_ton'] = df['Verbruik_l_100km'] / df['Gemiddelde_Gewicht_t']
    df['weight_adjusted_fuel_trend'] = df.groupby('VIN')['fuel_per_ton'].transform(
        lambda x: calculate_linear_trend(x, 30, 10)
    )
    
    # A4. Fuel Rolling Mean 7d
    print("  [4/10] fuel_rolling_mean_7d")
    df['fuel_rolling_mean_7d'] = df.groupby('VIN')['Verbruik_l_100km'].transform(
        lambda x: x.rolling(7, min_periods=4).mean()
    )
    
    # A5. Fuel Rolling Mean 30d
    print("  [5/10] fuel_rolling_mean_30d")
    df['fuel_rolling_mean_30d'] = df.groupby('VIN')['Verbruik_l_100km'].transform(
        lambda x: x.rolling(30, min_periods=10).mean()
    )
    
    # A6. DPA Score Trend
    print("  [6/10] dpa_score_trend_30d")
    df['dpa_score_trend_30d'] = df.groupby('VIN')['DPA_Score_Percent'].transform(
        lambda x: calculate_linear_trend(x, 30, 10)
    )
    
    # A7. Brake Score Trend
    print("  [7/10] brake_score_trend_30d")
    df['brake_score_trend_30d'] = df.groupby('VIN')['DPA_Remscore_Percent'].transform(
        lambda x: calculate_linear_trend(x, 30, 10)
    )
    
    # A8. Speed Performance Trend
    print("  [8/10] speed_performance_trend")
    df['speed_performance_trend'] = df.groupby('VIN')['Gemiddelde_Snelheid_kmh'].transform(
        lambda x: calculate_linear_trend(x, 30, 10)
    )
    
    # A9. Max Speed Drop from Peak - FIXED VERSION
    print("  [9/10] max_speed_drop_from_peak")
    df['historical_max_speed'] = df.groupby('VIN')['Max_Snelheid_kmh'].expanding().max().reset_index(level=0, drop=True)
    df['max_speed_drop_from_peak'] = (
        (df['historical_max_speed'] - df['Max_Snelheid_kmh']) / df['historical_max_speed']
    )
    df['max_speed_drop_from_peak'].fillna(0, inplace=True)
    
    # A10. Idle Trend
    print("  [10/10] idle_trend_30d")
    df['total_idle'] = df['Stationair_PTO_Percent'] + df['Stationair_Zonder_PTO_Percent']
    df['idle_trend_30d'] = df.groupby('VIN')['total_idle'].transform(
        lambda x: calculate_linear_trend(x, 30, 10)
    )
    
    print("  ✓ Complete!")
    return df

# ANOMALY DETECTION (8 features)

def add_anomaly_features(df):
    """Add features flagging sudden changes indicating acute problems."""
    print("\n[CATEGORY B] Anomaly Detection (8 features)")
    
    # B1. Fuel Spike Flag
    print("  [1/8] fuel_spike_flag")
    rm = df.groupby('VIN')['Verbruik_l_100km'].transform(lambda x: x.rolling(7, min_periods=4).mean())
    rs = df.groupby('VIN')['Verbruik_l_100km'].transform(lambda x: x.rolling(7, min_periods=4).std())
    df['fuel_spike_flag'] = (df['Verbruik_l_100km'] > (rm + 2 * rs)).astype(int)
    
    # B2. Zero Distance Flag
    print("  [2/8] zero_distance_flag")
    prev_7d_avg = df.groupby('VIN')['Afstand_km'].transform(
        lambda x: x.rolling(7, min_periods=4).mean().shift(1)
    )
    df['zero_distance_flag'] = ((df['Afstand_km'] == 0) & (prev_7d_avg > 50)).astype(int)
    
    # B3. Fuel Pct Change 3d
    print("  [3/8] fuel_pct_change_3d")
    fuel_3d = df.groupby('VIN')['Verbruik_l_100km'].shift(3)
    df['fuel_pct_change_3d'] = ((df['Verbruik_l_100km'] - fuel_3d) / fuel_3d * 100)
    df['fuel_pct_change_3d'].fillna(0, inplace=True)
    
    # B4. DPA Sudden Drop Flag
    print("  [4/8] dpa_sudden_drop_flag")
    rm = df.groupby('VIN')['DPA_Score_Percent'].transform(lambda x: x.rolling(7, min_periods=4).mean())
    rs = df.groupby('VIN')['DPA_Score_Percent'].transform(lambda x: x.rolling(7, min_periods=4).std())
    df['dpa_sudden_drop_flag'] = (df['DPA_Score_Percent'] < (rm - 1.5 * rs)).astype(int)
    
    # B5. Speed Sudden Drop Flag
    print("  [5/8] speed_sudden_drop_flag")
    rm = df.groupby('VIN')['Gemiddelde_Snelheid_kmh'].transform(lambda x: x.rolling(7, min_periods=4).mean())
    rs = df.groupby('VIN')['Gemiddelde_Snelheid_kmh'].transform(lambda x: x.rolling(7, min_periods=4).std())
    df['speed_sudden_drop_flag'] = (df['Gemiddelde_Snelheid_kmh'] < (rm - 2 * rs)).astype(int)
    
    # B6. Low Speed High Fuel Flag
    print("  [6/8] low_speed_high_fuel_flag")
    df['low_speed_high_fuel_flag'] = (
        (df['Gemiddelde_Snelheid_kmh'] < 50) & (df['Verbruik_l_100km'] > 18)
    ).astype(int)
    
    # B7. Max Speed Drop Flag - FIXED VERSION
    print("  [7/8] max_speed_drop_flag")
    hist_max = df.groupby('VIN')['Max_Snelheid_kmh'].expanding().max().reset_index(level=0, drop=True)
    df['max_speed_drop_flag'] = (df['Max_Snelheid_kmh'] < (hist_max * 0.85)).astype(int)
    
    # B8. Idle Spike Flag
    print("  [8/8] idle_spike_flag")
    rm = df.groupby('VIN')['total_idle'].transform(lambda x: x.rolling(7, min_periods=4).mean())
    rs = df.groupby('VIN')['total_idle'].transform(lambda x: x.rolling(7, min_periods=4).std())
    df['idle_spike_flag'] = (df['total_idle'] > (rm + 2 * rs)).astype(int)
    
    print("  ✓ Complete!")
    return df

# CUMULATIVE WEAR (6 features)

def add_cumulative_features(df):
    """Add features tracking total stress accumulation."""
    print("\n[CATEGORY C] Cumulative Wear (6 features)")
    
    # C1. Cumulative Distance
    print("  [1/6] cumulative_distance_km")
    df['cumulative_distance_km'] = df.groupby('VIN')['Afstand_km'].cumsum()
    
    # C2. Cumulative Operating Hours
    print("  [2/6] cumulative_operating_hours")
    df['daily_hours'] = df['Afstand_km'] / df['Gemiddelde_Snelheid_kmh']
    df['cumulative_operating_hours'] = df.groupby('VIN')['daily_hours'].cumsum()
    
    # C3. Cumulative Harsh Braking
    print("  [3/6] cumulative_harsh_braking")
    df['harsh_brake_distance'] = (df['Duur_Abrupt_Remmen_Percent'] / 100) * df['Afstand_km']
    df['cumulative_harsh_braking'] = df.groupby('VIN')['harsh_brake_distance'].cumsum()
    
    # C4. Cumulative Harsh Acceleration
    print("  [4/6] cumulative_harsh_accel")
    df['harsh_accel_distance'] = (df['Duur_Zwaar_Gaspedaalgebruik_Percent'] / 100) * df['Afstand_km']
    df['cumulative_harsh_accel'] = df.groupby('VIN')['harsh_accel_distance'].cumsum()
    
    # C5. Cumulative Idle Hours
    print("  [5/6] cumulative_idle_hours")
    df['idle_hours'] = (df['total_idle'] / 100) * df['daily_hours']
    df['cumulative_idle_hours'] = df.groupby('VIN')['idle_hours'].cumsum()
    
    # C6. Days in Operation
    print("  [6/6] days_in_operation")
    df['first_seen'] = df.groupby('VIN')['Date'].transform('min')
    df['days_in_operation'] = (df['Date'] - df['first_seen']).dt.days
    
    print("  ✓ Complete!")
    return df

# EFFICIENCY & PERFORMANCE (6 features)

def add_efficiency_features(df):
    """Add efficiency ratio features."""
    print("\n[CATEGORY D] Efficiency & Performance (6 features)")
    
    # D1. Weight-Adjusted Fuel
    print("  [1/6] weight_adjusted_fuel")
    df['weight_adjusted_fuel'] = df['Verbruik_l_100km'] / df['Gemiddelde_Gewicht_t']
    
    # D2. Total Idle (already calculated)
    print("  [2/6] total_idle (already calculated)")
    
    # D3. Brake Intensity
    print("  [3/6] brake_intensity_per_km")
    df['brake_intensity_per_km'] = df['Rempedaal'] / df['Afstand_km']
    df['brake_intensity_per_km'].replace([np.inf, -np.inf], 0, inplace=True)
    df['brake_intensity_per_km'].fillna(0, inplace=True)
    
    # D4. Harsh Event Density
    print("  [4/6] harsh_event_density")
    df['harsh_event_density'] = (
        (df['Duur_Abrupt_Remmen_Percent'] + df['Duur_Zwaar_Gaspedaalgebruik_Percent']) 
        / df['Afstand_km'] * 100
    )
    df['harsh_event_density'].replace([np.inf, -np.inf], 0, inplace=True)
    df['harsh_event_density'].fillna(0, inplace=True)
    
    # D5. Speed Efficiency
    print("  [5/6] speed_efficiency")
    df['speed_efficiency'] = df['Gemiddelde_Snelheid_kmh'] / df['Max_Snelheid_kmh']
    df['speed_efficiency'].replace([np.inf, -np.inf], 0, inplace=True)
    df['speed_efficiency'].fillna(0, inplace=True)
    
    # D6. Driver Behavior Score
    print("  [6/6] driver_behavior_score")
    df['driver_behavior_score'] = (
        df['DPA_Score_Percent'] + df['DPA_Anticipatie_Score_Percent'] + df['DPA_Remscore_Percent']
    ) / 3
    
    print("  ✓ Complete!")
    return df

# MAIN PIPELINE

def engineer_features(input_file, output_file=None):
    """
    Main feature engineering pipeline.
    
    Parameters:
    -----------
    input_file : str
        Path to input CSV
    output_file : str, optional
        Path to save output
        
    Returns:
    --------
    pd.DataFrame
        Dataframe with engineered features
    """
    print("="*80)
    print("VEHICLE PREDICTIVE MAINTENANCE - FEATURE ENGINEERING")
    print("="*80)
    print(f"Input: {input_file}\n")
    
    # Load data
    df = load_and_prepare_data(input_file)
    
    # Engineer features
    df = add_degradation_features(df)
    df = add_anomaly_features(df)
    df = add_cumulative_features(df)
    df = add_efficiency_features(df)
    
    # Summary
    print("\n" + "="*80)
    print("FEATURE ENGINEERING COMPLETE!")
    print("="*80)
    print(f"Total columns: {len(df.columns)}")
    print(f"New features: {len(df.columns) - 31}")
    
    # List features
    new_features = [
        'fuel_trend_30d', 'fuel_volatility_30d', 'weight_adjusted_fuel_trend',
        'fuel_rolling_mean_7d', 'fuel_rolling_mean_30d', 'dpa_score_trend_30d',
        'brake_score_trend_30d', 'speed_performance_trend', 'max_speed_drop_from_peak',
        'idle_trend_30d', 'fuel_spike_flag', 'zero_distance_flag', 'fuel_pct_change_3d',
        'dpa_sudden_drop_flag', 'speed_sudden_drop_flag', 'low_speed_high_fuel_flag',
        'max_speed_drop_flag', 'idle_spike_flag', 'cumulative_distance_km',
        'cumulative_operating_hours', 'cumulative_harsh_braking', 'cumulative_harsh_accel',
        'cumulative_idle_hours', 'days_in_operation', 'weight_adjusted_fuel',
        'brake_intensity_per_km', 'harsh_event_density', 'speed_efficiency',
        'driver_behavior_score', 'total_idle'
    ]
    
    print(f"\nEngineered Features ({len(new_features)}):")
    for i, feat in enumerate(new_features, 1):
        print(f"  {i:2d}. {feat}")
    
    # Save
    if output_file:
        print(f"\nSaving to: {output_file}")
        df.to_csv(output_file, index=False)
        print("✓ Saved!")
    
    return df

def get_high_risk_vehicles(df, top_n=10):
    """Identify vehicles at highest failure risk."""
    latest = df.sort_values('Date').groupby('VIN').tail(1).copy()
    
    risk_score = (
        0.25 * latest['fuel_trend_30d'].clip(lower=0) +
        0.20 * latest['fuel_volatility_30d'] +
        0.15 * latest['fuel_spike_flag'] +
        0.15 * latest['zero_distance_flag'] +
        0.10 * latest['max_speed_drop_from_peak'] +
        0.10 * latest['low_speed_high_fuel_flag'] +
        0.05 * latest['max_speed_drop_flag']
    )
    
    latest['risk_score'] = risk_score
    
    return latest.nlargest(top_n, 'risk_score')[
        ['VIN', 'Voertuignaam', 'Date', 'risk_score', 'fuel_trend_30d', 
         'fuel_volatility_30d', 'cumulative_distance_km']
    ]

def generate_alerts(df):
    """Generate maintenance alert levels - CALIBRATED THRESHOLDS."""
    df = df.copy()
    
    # CRITICAL: Immediate action (~1-3% of data)
    critical = (
        (df['fuel_spike_flag'] == 1) |
        (df['zero_distance_flag'] == 1) |
        (df['max_speed_drop_flag'] == 1) |
        (df['fuel_pct_change_3d'].abs() > 50)  # Very lenient: 50%
    )
    
    # WARNING: Schedule maintenance soon (~7-15% of data)
    warning = (
        (df['fuel_trend_30d'] > 0.5) |  # Very lenient: 0.5
        (df['fuel_volatility_30d'] > 8.0) |  # Very lenient: 8.0
        (df['low_speed_high_fuel_flag'] == 1) |
        (df['max_speed_drop_from_peak'] > 0.30)  # Very lenient: 30%
    )
    
    df['alert_level'] = 'NORMAL'
    df.loc[warning, 'alert_level'] = 'WARNING'
    df.loc[critical, 'alert_level'] = 'CRITICAL'
    
    return df

def validate_feature_ranges(df):
    """Check if feature values are reasonable."""
    print("\n" + "="*80)
    print("FEATURE VALIDATION")
    print("="*80)
    
    checks = {
        'fuel_trend_30d': (-2, 2),  # Should be small daily changes
        'fuel_volatility_30d': (0, 10),  # Reasonable std dev
        'weight_adjusted_fuel': (0, 10),  # L/100km per ton
        'cumulative_distance_km': (0, 500000),  # Max reasonable distance
    }
    
    print("\nChecking feature value ranges:")
    issues_found = False
    
    for feature, (min_val, max_val) in checks.items():
        if feature in df.columns:
            actual_min = df[feature].min()
            actual_max = df[feature].max()
            
            if actual_min < min_val or actual_max > max_val:
                print(f"  {feature}: [{actual_min:.2f}, {actual_max:.2f}] (expected [{min_val}, {max_val}])")
                issues_found = True
            else:
                print(f"   {feature}: [{actual_min:.2f}, {actual_max:.2f}]")
    
    if not issues_found:
        print("\n All features within expected ranges!")
    else:
        print("\n Some features have unexpected values - review data quality")
    
    return df

# EXECUTION

if __name__ == "__main__":
    # Paths
    INPUT = r"C:\Users\sasha\Downloads\vehicle_data_labeled.csv"
    OUTPUT = r"C:\Users\sasha\Downloads\vehicle_data_with_features.csv"
    
    try:
        # Engineer features
        df = engineer_features(INPUT, OUTPUT)
        
        # High risk vehicles
        print("\n" + "="*80)
        print("HIGH RISK VEHICLES")
        print("="*80)
        high_risk = get_high_risk_vehicles(df, 10)
        print(high_risk.to_string())
        
        # Alerts
        print("\n" + "="*80)
        print("ALERT SUMMARY")
        print("="*80)
        df_alerts = generate_alerts(df)
        print(df_alerts['alert_level'].value_counts())
        
        print("\n" + "="*80)
        print("✓ SUCCESS!")
        print("="*80)
        
    except Exception as e:
        print(f"\n ERROR: {e}")
        import traceback
        traceback.print_exc()