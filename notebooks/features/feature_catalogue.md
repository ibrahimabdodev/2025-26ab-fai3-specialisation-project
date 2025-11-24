# PREDICTIVE MAINTENANCE FEATURES
## Quick Reference Guide - 30 Features for Truck Failure Prediction

**Results:** 56% Normal | 37% Warning | 7% Critical

---

## ALL 30 FEATURES - QUICK REFERENCE

### CATEGORY A: DEGRADATION TRENDS (10 Features)
*Detect vehicles declining over time*

| # | Feature | What It Does | Why It Matters | Threshold |
|---|---------|--------------|----------------|-----------|
| 1 | `fuel_trend_30d` | 30-day fuel consumption slope | Increasing fuel = engine degrading | >0.5 L/100km/day |
| 2 | `fuel_volatility_30d` | Fuel consumption consistency | Erratic = intermittent problems | >8.0 std dev |
| 3 | `weight_adjusted_fuel_trend` | Efficiency trend per ton | Pure efficiency signal, fair comparison | >0.05/day |
| 4 | `fuel_rolling_mean_7d` | 7-day fuel average | Short-term baseline | - |
| 5 | `fuel_rolling_mean_30d` | 30-day fuel average | Long-term baseline | - |
| 6 | `dpa_score_trend_30d` | Driver score trend | Declining = driver/vehicle issue | <-0.5%/day |
| 7 | `brake_score_trend_30d` | Brake performance trend | Declining = brake wear | <-0.5%/day |
| 8 | `speed_performance_trend` | Average speed trend | Declining = power loss | <-0.5 km/h/day |
| 9 | `max_speed_drop_from_peak` | Drop from historical max | Can't reach top speed = problem | >30% |
| 10 | `idle_trend_30d` | Idle time trend | Increasing = vehicle struggling | >0.5%/day |

### CATEGORY B: ANOMALY DETECTION (8 Features)
*Flag sudden problems requiring immediate action*

| # | Feature | What It Detects | Action | Threshold |
|---|---------|-----------------|--------|-----------|
| 11 | `fuel_spike_flag` | Sudden fuel jump | Investigate now | >2 std dev |
| 12 | `zero_distance_flag` | Unexpected downtime | Check for breakdown | Distance=0 |
| 13 | `fuel_pct_change_3d` | Rapid fuel change | Immediate inspection | >50% in 3 days |
| 14 | `dpa_sudden_drop_flag` | Driver score crash | Investigate cause | <1.5 std dev |
| 15 | `speed_sudden_drop_flag` | Power loss | Check engine | <2 std dev |
| 16 | `low_speed_high_fuel_flag` | Struggling vehicle | Transmission issue | Speed<50 & Fuel>18 |
| 17 | `max_speed_drop_flag` | Severe power loss | Immediate check | <85% of max |
| 18 | `idle_spike_flag` | Abnormal idle time | Route/vehicle issue | >2 std dev |

### CATEGORY C: CUMULATIVE WEAR (6 Features)
*Track total stress for maintenance scheduling*

| # | Feature | What It Tracks | Maintenance Use | Threshold |
|---|---------|----------------|-----------------|-----------|
| 19 | `cumulative_distance_km` | Total kilometers | Base wear indicator | 100k/200k km |
| 20 | `cumulative_operating_hours` | Total engine runtime | Hour-based maintenance | 5k/10k hours |
| 21 | `cumulative_harsh_braking` | Total harsh brake distance | Brake pad wear | Fleet 75th % |
| 22 | `cumulative_harsh_accel` | Total aggressive accel | Transmission wear | Fleet 75th % |
| 23 | `cumulative_idle_hours` | Total idle time | DPF clogging | Regular regen |
| 24 | `days_in_operation` | Days since first seen | Age-related wear | - |

### CATEGORY D: EFFICIENCY RATIOS (6 Features)
*Operational health indicators*

| # | Feature | What It Measures | Use Case |
|---|---------|------------------|----------|
| 25 | `weight_adjusted_fuel` | Fuel per ton | Fair efficiency comparison |
| 26 | `total_idle` | Combined idle time | Operational efficiency |
| 27 | `brake_intensity_per_km` | Brakes per km | Wear rate estimation |
| 28 | `harsh_event_density` | Aggressive events/100km | Driver safety scoring |
| 29 | `speed_efficiency` | Avg/max speed ratio | Performance capability |
| 30 | `driver_behavior_score` | Combined DPA scores | Overall driver quality |

---

## QUICK DECISION GUIDE

| Alert Level | Triggers | Action | Timeline |
|-------------|----------|--------|----------|
| **CRITICAL** | Fuel spike, Zero distance, Max speed drop, 50%+ fuel change | Inspect within 24h | 0-1 week |
| **WARNING** | Fuel trend >0.5, Volatility >8.0, Speed drop >30% | Schedule within 7 days | 1-4 weeks |
| **NORMAL** | None of above | Monitor trends | Ongoing |

---

## CURRENT STATUS

**Implemented:**  All 30 features | Data cleaning (removed 15.2% outliers)  
**Pending:**  Mechanical validation | Threshold tuning

**Known Limitations:**
- No historical failure data 
- Conservative thresholds → May include 10-20% false positives in WARNING
- Uniform thresholds → Not vehicle-model specific yet

**Validation Needed:**
1. Confirm top 10 high-risk vehicles actually have issues
2. Validate fuel volatility >8.0 threshold appropriateness  
3. Confirm maintenance schedules (100k km, 5k hours, etc.)
4. Check if all trucks have DPF systems

---

## RESULTS

**Data Quality:** 43,008 clean records (from 50,691 original)  
**Alert Distribution:** 56% Normal | 37% Warning | 7% Critical  
**Top Risk Vehicle:** BB-774-G (fuel volatility 9.47)

---
