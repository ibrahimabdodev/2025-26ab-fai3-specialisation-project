# Data Quality Report: Time-Series Labeled (Line-Item Level)

**Generated:** 2025-11-11 12:49:44  
**Rows:** 1,370,091  
**Columns:** 116  

---

## Executive Summary

**Status:** 🔴 POOR (45/100)
**Assessment:** Critical issues

**Key Issues:**
- High missing data (14.1%)
- VIN duplicates (1,347,013)
- Ancient dates in Posting Date
- Ancient dates in Completion Date

---

## 1. Dataset Overview

### Shape & Memory
- **Rows:** 1,370,091
- **Columns:** 116
- **Memory Usage:** 5980.4 MB

### Column Types

- **object:** 74 columns
- **float64:** 36 columns
- **datetime64[ns]:** 5 columns
- **int64:** 1 columns

## 2. Missing Data Analysis

### Overall Completeness
- **Total cells:** 158,930,556
- **Missing cells:** 22,399,842
- **Completeness:** 85.91%

### Missing by Column (>0% missing)

| Column | Missing | % Missing | Status |
|--------|---------|-----------|--------|
| `Variant Code` | 1,370,091 | 100.00% | ⚠️ WARNING |
| `Prod_ Year_vehicle` | 1,370,091 | 100.00% | ⚠️ WARNING |
| `VIN_vehicle` | 1,364,780 | 99.61% | ⚠️ WARNING |
| `VIN_service` | 1,364,780 | 99.61% | ⚠️ WARNING |
| `License No_` | 1,364,780 | 99.61% | ⚠️ WARNING |
| `Fabrication Code` | 1,106,069 | 80.73% | ⚠️ WARNING |
| `CVM Fleet Number` | 786,518 | 57.41% | ⚠️ WARNING |
| `will_fail_90d` | 595,199 | 43.44% | ✅ OK |
| `will_fail_60d` | 560,336 | 40.90% | ✅ OK |
| `will_fail_30d` | 523,997 | 38.25% | ✅ OK |
| `Amount_mean` | 332,528 | 24.27% | ✅ OK |
| `service_recency` | 332,528 | 24.27% | ✅ OK |
| `days_since_last_service` | 332,528 | 24.27% | ✅ OK |
| `mileage_category` | 332,528 | 24.27% | ✅ OK |
| `Amount_std` | 332,528 | 24.27% | ✅ OK |
| `Amount_max` | 332,528 | 24.27% | ✅ OK |
| `is_censored_90d` | 332,528 | 24.27% | ✅ OK |
| `total_cost` | 332,528 | 24.27% | 🔴 CRITICAL |
| `last_service_date` | 332,528 | 24.27% | ✅ OK |
| `first_service_date` | 332,528 | 24.27% | ✅ OK |
| `service_count` | 332,528 | 24.27% | 🔴 CRITICAL |
| `service_freq_per_year` | 332,528 | 24.27% | ✅ OK |
| `avg_service_cost` | 332,528 | 24.27% | ✅ OK |
| `Mileage_service_y` | 332,528 | 24.27% | ✅ OK |
| `age_years` | 332,528 | 24.27% | ✅ OK |
| `overall_component_health` | 332,528 | 24.27% | ✅ OK |
| `is_censored_60d` | 332,528 | 24.27% | ✅ OK |
| `is_censored_30d` | 332,528 | 24.27% | ✅ OK |
| `engineered_at` | 332,528 | 24.27% | ✅ OK |
| `needs_immediate_attention` | 332,528 | 24.27% | ✅ OK |
| `priority_flag` | 332,528 | 24.27% | ✅ OK |
| `cost_per_km` | 332,528 | 24.27% | ✅ OK |
| `service_risk_score` | 332,528 | 24.27% | ✅ OK |
| `vehicle_risk_score` | 332,528 | 24.27% | ✅ OK |
| `maintenance_risk_score` | 332,528 | 24.27% | ✅ OK |
| `brake_health_score` | 332,528 | 24.27% | ✅ OK |
| `filters_mentions` | 332,528 | 24.27% | ✅ OK |
| `cost_category` | 332,528 | 24.27% | ✅ OK |
| `engine_mentions` | 332,528 | 24.27% | ✅ OK |
| `transmission_health_score` | 332,528 | 24.27% | ✅ OK |
| `brakes_mentions` | 332,528 | 24.27% | ✅ OK |
| `transmission_mentions` | 332,528 | 24.27% | ✅ OK |
| `engine_health_score` | 332,528 | 24.27% | ✅ OK |
| `Colour` | 227,314 | 16.59% | ✅ OK |
| `Model Code_vehicle` | 213,979 | 15.62% | ✅ OK |
| `Engine Type Code_vehicle` | 202,060 | 14.75% | ✅ OK |
| `target` | 192,659 | 14.06% | ✅ OK |
| `Cabin Type Code` | 106,786 | 7.79% | ✅ OK |
| `Location` | 41,895 | 3.06% | ✅ OK |
| `CVM Axle Type Code` | 17,064 | 1.25% | ✅ OK |
| `License No__vehicle` | 12,709 | 0.93% | ✅ OK |
| `License No__service` | 5,311 | 0.39% | ✅ OK |

## 3. Duplicate Analysis

### Full Row Duplicates
- **Count:** 0
- **Status:** ✅ OK

### VIN Duplicates
- **Count:** 1,347,013
- **Status:** 🔴 CRITICAL

## 4. Numeric Features Analysis

### Service Count

| Statistic | Value |
|-----------|-------|
| Count | 1,037,563 |
| Mean | 9.40 |
| Std | 34.32 |
| Min | 1.00 |
| 1% | 1.00 |
| 5% | 1.00 |
| 25% | 2.00 |
| 50% (Median) | 5.00 |
| 75% | 10.00 |
| 95% | 22.00 |
| 99% | 39.00 |
| Max | 785.00 |

**Quality Issues:**
- ⚠️ Max service count (785) is unusually high

### Total Cost (€)

| Statistic | Value |
|-----------|-------|
| Count | 1,037,563 |
| Mean | 12,080.79 |
| Std | 27,557.75 |
| Min | -64.64 |
| 1% | 78.21 |
| 5% | 274.72 |
| 25% | 2,252.36 |
| 50% (Median) | 6,650.87 |
| 75% | 14,953.98 |
| 95% | 35,080.39 |
| 99% | 62,246.01 |
| Max | 631,467.93 |

**Quality Issues:**
- ⚠️ Max cost (€631,467.93) exceeds reasonable limit
- 🔴 Negative costs detected: 4 records

### Age (years)

| Statistic | Value |
|-----------|-------|
| Count | 1,037,563 |
| Mean | 55.31 |
| Std | 102.76 |
| Min | -0.13 |
| 1% | 0.66 |
| 5% | 1.55 |
| 25% | 4.25 |
| 50% (Median) | 6.83 |
| 75% | 12.93 |
| 95% | 272.24 |
| 99% | 272.66 |
| Max | 272.82 |

**Quality Issues:**
- ⚠️ Max age (272.8 years) exceeds reasonable limit
- 🔴 Negative age detected: 30 records
- ⚠️ 191,161 outliers (18.4%) detected (IQR method)

### Engine Health Score

| Statistic | Value |
|-----------|-------|
| Count | 1,037,563 |
| Mean | 6.44 |
| Std | 3.21 |
| Min | 0.00 |
| 1% | 0.00 |
| 5% | 0.00 |
| 25% | 4.75 |
| 50% (Median) | 7.00 |
| 75% | 10.00 |
| 95% | 10.00 |
| 99% | 10.00 |
| Max | 10.00 |

**Quality:** ✅ No issues detected

### Overall Health Score

| Statistic | Value |
|-----------|-------|
| Count | 1,037,563 |
| Mean | 7.80 |
| Std | 1.84 |
| Min | 0.00 |
| 1% | 2.33 |
| 5% | 4.33 |
| 25% | 6.67 |
| 50% (Median) | 8.19 |
| 75% | 9.20 |
| 95% | 10.00 |
| 99% | 10.00 |
| Max | 10.00 |

**Quality:** ✅ No issues detected

### Risk Score

| Statistic | Value |
|-----------|-------|
| Count | 1,037,563 |
| Mean | 7.33 |
| Std | 3.36 |
| Min | 0.00 |
| 1% | 0.00 |
| 5% | 0.00 |
| 25% | 5.00 |
| 50% (Median) | 7.00 |
| 75% | 9.00 |
| 95% | 12.00 |
| 99% | 15.00 |
| Max | 15.00 |

**Quality:** ✅ No issues detected

### Failure 30d (target)

| Statistic | Value |
|-----------|-------|
| Count | 846,094 |
| Mean | 0.20 |
| Std | 0.40 |
| Min | 0.00 |
| 1% | 0.00 |
| 5% | 0.00 |
| 25% | 0.00 |
| 50% (Median) | 0.00 |
| 75% | 0.00 |
| 95% | 1.00 |
| 99% | 1.00 |
| Max | 1.00 |

**Quality Issues:**
- ⚠️ 171,033 outliers (20.2%) detected (IQR method)
- ⚠️ High zero inflation: 675,061 zeros (79.8%)

### Failure 60d (target)

| Statistic | Value |
|-----------|-------|
| Count | 809,755 |
| Mean | 0.36 |
| Std | 0.48 |
| Min | 0.00 |
| 1% | 0.00 |
| 5% | 0.00 |
| 25% | 0.00 |
| 50% (Median) | 0.00 |
| 75% | 1.00 |
| 95% | 1.00 |
| 99% | 1.00 |
| Max | 1.00 |

**Quality Issues:**
- ⚠️ High zero inflation: 518,941 zeros (64.1%)

### Failure 90d (target)

| Statistic | Value |
|-----------|-------|
| Count | 774,892 |
| Mean | 0.49 |
| Std | 0.50 |
| Min | 0.00 |
| 1% | 0.00 |
| 5% | 0.00 |
| 25% | 0.00 |
| 50% (Median) | 0.00 |
| 75% | 1.00 |
| 95% | 1.00 |
| 99% | 1.00 |
| Max | 1.00 |

**Quality Issues:**
- ⚠️ High zero inflation: 398,820 zeros (51.5%)

## 5. Categorical Features Analysis

### priority_flag

| Value | Count | % |
|-------|-------|---|
| medium | 418,971 | 30.6% |
| high | 337,189 | 24.6% |
| *NULL* | 332,528 | 24.3% |
| critical | 161,567 | 11.8% |
| low | 119,836 | 8.7% |

### service_recency

| Value | Count | % |
|-------|-------|---|
| recent | 348,724 | 25.5% |
| current | 335,613 | 24.5% |
| *NULL* | 332,528 | 24.3% |
| due_soon | 314,722 | 23.0% |
| overdue | 38,504 | 2.8% |

### mileage_category

| Value | Count | % |
|-------|-------|---|
| very_high | 571,813 | 41.7% |
| *NULL* | 332,528 | 24.3% |
| very_low | 195,290 | 14.3% |
| high | 128,178 | 9.4% |
| medium | 71,577 | 5.2% |
| low | 70,705 | 5.2% |

### cost_category

| Value | Count | % |
|-------|-------|---|
| very_high | 390,667 | 28.5% |
| *NULL* | 332,528 | 24.3% |
| high | 208,830 | 15.2% |
| very_low | 172,567 | 12.6% |
| medium | 157,885 | 11.5% |
| low | 107,614 | 7.9% |

## 6. Date Features Analysis

### Initial Registration_service

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-09-19 00:00:00
- **Null count:** 0

**Issues:**
- ⚠️ 237,679 dates before 2000-01-01

### Order Date

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-11-05 00:00:00
- **Null count:** 0

**Issues:**
- ⚠️ 15 dates before 2000-01-01

### Posting Date

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-10-29 00:00:00
- **Null count:** 0

**Issues:**
- ⚠️ 107,373 dates before 2000-01-01

### Creation Date

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-10-29 00:00:00
- **Null count:** 0

**Issues:**
- ⚠️ 15 dates before 2000-01-01

### Shipment Date

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-11-05 00:00:00
- **Null count:** 0

**Issues:**
- ⚠️ 14 dates before 2000-01-01

### Pickup Date

- **Min date:** 2008-07-15 00:00:00
- **Max date:** 2025-12-18 00:00:00
- **Null count:** 0

**Quality:** ✅ All dates within valid range

### Completion Date

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-10-29 00:00:00
- **Null count:** 0

**Issues:**
- ⚠️ 43,466 dates before 2000-01-01

### first_service_date

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-10-21 00:00:00
- **Null count:** 332,528

**Issues:**
- ⚠️ 684 dates before 2000-01-01

### last_service_date

- **Min date:** 1753-01-01 00:00:00
- **Max date:** 2025-10-24 00:00:00
- **Null count:** 332,528

**Issues:**
- ⚠️ 28 dates before 2000-01-01

### engineered_at

- **Min date:** 2025-11-08 01:16:58.454837
- **Max date:** 2025-11-08 01:21:09.130963
- **Null count:** 332,528

**Quality:** ✅ All dates within valid range

## 7. Target Variable Analysis

### 30-Day Failure Prediction

- **Censored:** 191,469 (14.0%)
- **Usable samples:** 846,094
- **Failures (1):** 171,033 (20.2%)
- **No failure (0):** 675,061 (79.8%)
- **Class ratio:** 3.9:1 (neg:pos)

✅ **Balanced:** Minority class is 20.2%

### 60-Day Failure Prediction

- **Censored:** 227,808 (16.6%)
- **Usable samples:** 809,755
- **Failures (1):** 290,814 (35.9%)
- **No failure (0):** 518,941 (64.1%)
- **Class ratio:** 1.8:1 (neg:pos)

✅ **Balanced:** Minority class is 35.9%

### 90-Day Failure Prediction

- **Censored:** 262,671 (19.2%)
- **Usable samples:** 774,892
- **Failures (1):** 376,072 (48.5%)
- **No failure (0):** 398,820 (51.5%)
- **Class ratio:** 1.1:1 (neg:pos)

✅ **Balanced:** Minority class is 48.5%

## 8. Feature Correlation Analysis

⚠️ **Found 1 highly correlated feature pairs** (|r| > 0.95)

| Feature 1 | Feature 2 | Correlation |
|-----------|-----------|-------------|
| `avg_service_cost` | `Amount_mean` | 1.000 |

**Recommendation:** Consider removing redundant features before modeling.

## 9. Data Integrity Checks

### Passed Checks

- ✅ Cost aggregation consistency
- ✅ Health scores within valid range [0-10]
- ✅ 30d target: censored rows properly marked as NaN
- ✅ 60d target: censored rows properly marked as NaN
- ✅ 90d target: censored rows properly marked as NaN
- ✅ No unreasonable future dates detected

✅ **All integrity checks passed**

## 10. Recommendations

- 🔧 **High missing data:** Consider imputation strategies or feature removal
- 🔧 **Order Date:** Contains ancient dates - verify or filter
- 🔧 **Posting Date:** Contains ancient dates - verify or filter
- 🔧 **Creation Date:** Contains ancient dates - verify or filter
- 🔧 **Shipment Date:** Contains ancient dates - verify or filter
- 🔧 **Completion Date:** Contains ancient dates - verify or filter
- 🔧 **first_service_date:** Contains ancient dates - verify or filter
- 🔧 **last_service_date:** Contains ancient dates - verify or filter

---

**Report generated:** 2025-11-11 12:50:29  
**Generator:** `generate_dq_reports.py`  