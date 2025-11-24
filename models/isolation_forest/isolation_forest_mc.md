# Model Card – V1 Isolation Forest Maintenance Risk Model

## 1. Problem framing

This notebook implements a **V1 anomaly-based maintenance risk model** for a truck fleet.

- The goal is **not** to predict actual breakdowns with a known accuracy.
- Instead, the model performs **unsupervised anomaly detection** on daily, engineered telemetry features to:
  - Flag **unusual vehicle–day behaviour**.
  - Aggregate these flags into a **vehicle-level maintenance priority ranking**.
  - Provide **early warning and prioritisation** for planners and mechanics.

Because no confirmed failure / repair labels are available in this version, results must be interpreted as **“risk / anomaly scores”**, not as calibrated failure probabilities.

---

## 2. Data used and splits

**Data grain**

- Each row represents a **vehicle–day** in the test period.
- Test set used in this notebook:
  - `daily_predictions.csv` – **6,039** daily records.
  - **575** distinct VINs.
  - Dates from **2025-10-02** to **2025-10-19** (18 days).
  - ≈ **10.5 days per vehicle** on average.

**Features**

- The model uses **56 numeric features** (see `feature_importance.csv`), including:
  - Fuel / CO₂ and efficiency metrics  
    e.g. `CO2_Emissie_gr_km`, `brandstofverbruikl100km`, `Verbruik_l_100km`, `fuel_per_ton`, `weight_adjusted_fuel`
  - Idling behaviour  
    e.g. `total_idle`, `Duur_Stationair_Percent`, `Stationair_Zonder_PTO_Percent`
  - Speed and driving efficiency  
    e.g. `speed_efficiency`, `Gemiddelde_Snelheid_kmh`
- Features are **scaled** (zero mean, unit variance) before training (see `X_train_scaled`, `X_val_scaled`, `X_test_scaled` in the notebook).

**Splits**

- Data is split into:
  - **Train**: used to fit the IsolationForest and the risk-score scaling.
  - **Validation**: used for basic sanity checks (e.g. anomaly rate vs train).
  - **Test**: used for final daily predictions and vehicle ranking (exported in the CSVs above).

---

## 3. Model choice and parameters

**Algorithm**

- **IsolationForest** (unsupervised anomaly detection) from scikit-learn.

**Configuration (from the notebook)**

- `contamination = 0.10`  
  → Model is instructed that roughly **10%** of training records should be treated as anomalies.
- `n_estimators = 100`
- `max_samples = 'auto'`
- `random_state = 42`
- `n_jobs = -1` (use all cores)

**Scoring & outputs**

1. For each set (train, val, test), the model computes the **decision function**.
2. Scores are converted to a **0–1 risk score**:
   - A MinMaxScaler is fit on the **train** scores.
   - Risk score = `1 - scaled_score`  
     → **Higher** values = more anomalous.
   - This risk is saved as `maintenance_risk_score` in `daily_predictions.csv`.
3. A binary anomaly flag is derived:
   - `needs_maintenance = 1` if `model.predict(...) == -1`
   - `needs_maintenance = 0` otherwise.

**Observed anomaly rates (from the reliability summary)**

- Train: **10.0%** (as configured)
- Validation: **14.8%**
- Test: **16.5%**  
  → On the test period (6,039 daily records), **994** records are flagged as anomalous.

These higher anomaly rates on val/test suggest **more unusual behaviour** in those periods according to the model, which is an interesting finding, but **not yet validated** against real failures.

**Vehicle-level ranking**

Using `daily_predictions.csv`, the notebook aggregates to `maintenance_priority_ranking_updated.csv` (575 vehicles), computing per VIN:

- `Failure_Days` – number of anomalous days (`needs_maintenance = 1`).
- `Total_Days` – total days observed in test.
- `Failure_Rate_Pct` – `Failure_Days / Total_Days * 100`.
- `Avg_Risk_Score` – mean `maintenance_risk_score` over the vehicle–days.
- `Priority` – category based on `Failure_Rate_Pct`:
  - `SAFE`   : ~0% anomalous days  
  - `LOW`    : (0, 10]%  
  - `MEDIUM` : (10, 30]%  
  - `HIGH`   : (30, 100]  
- `Confidence` – simple measure of data sufficiency:
  - `Confidence = clip(Total_Days / 15, 0, 1)`  
  - Vehicles with ≥15 days → Confidence ≈ 1.0; fewer days → proportionally lower.

**Distribution (all 575 vehicles)**

- `SAFE`: 250
- `LOW`: 105
- `MEDIUM`: 104
- `HIGH`: 116

**Reliability filter**

- A **reliable subset** is defined as vehicles with at least 5 days of observation:
  - **520 / 575** vehicles (90.4%) have `Total_Days ≥ 5`.
  - In this subset:
    - `SAFE`: 220
    - `LOW`: 105
    - `MEDIUM`: 99
    - `HIGH`: 96
- For operational use, the notebook highlights vehicles that are:
  - `Priority == 'HIGH'` **and**
  - `Confidence ≥ 0.6`  
  → **71 vehicles** meet this criterion; these typically have **9–15 anomalous days** and **93–100%** anomaly rates, making them strong candidates for inspection.

---

## 4. Limitations and next steps

### Limitations

1. **No ground-truth failures or repair labels in V1**
   - The model is trained purely on **unlabeled feature data**.
   - `Failure_Days` and `Failure_Rate_Pct` represent **“days flagged as anomalous by the model”**, **not actual mechanical failures**.
   - We cannot compute standard supervised metrics:
     - No precision, recall, F1, ROC/PR curves, or “X% accuracy”.

2. **Design choices, not calibrated thresholds**
   - `contamination = 0.10` on train is a **chosen** anomaly rate, not optimized against actual failures.
   - Priority bins (SAFE/LOW/MEDIUM/HIGH), the minimum of 5 days for reliability, and the `Confidence = Total_Days / 15` scaling are **heuristics**, not yet validated by outcomes.

3. **Interpretation of anomalies**
   - Anomalies indicate **“unusual vs the fleet / historical pattern”**.
   - They may be caused by:
     - Genuine mechanical issues,
     - Operational changes (routes, loads, drivers),
     - External factors (weather, traffic),
     - Or data-quality problems (sensor noise, missing/shifted signals).
   - The model does **not** distinguish between these causes.

### Next steps

To evolve this into a **true predictive maintenance model**:

1. **Collect ground-truth labels**
   - Log unplanned breakdowns and significant repairs per VIN with dates and components.
   - Link these events to the feature timelines used in this model.

2. **Define supervised targets**
   - Example: “failure within the next 30 days” (yes/no), or “unplanned workshop visit in next N km/days”.

3. **Train supervised models**
   - Use both the original engineered features and the anomaly-based metrics (Failure_Rate_Pct, Avg_Risk_Score, etc.).
   - Ensure **time-based splits** (train on older periods, test on newer).

4. **Evaluate and calibrate**
   - Measure recall, precision, and lead time to failure.
   - Tune thresholds (e.g. what risk score / priority level triggers an alert) based on:
     - Operational capacity (how many inspections can be handled),
     - Cost of missed failures vs false alarms.

5. **Feedback loop with domain experts**
   - Share “High & Confident” vehicle lists with planners and mechanics.
   - Collect feedback: which anomalies correspond to real issues vs benign behaviour.
   - Use this feedback to refine features, thresholds, and model choice.
