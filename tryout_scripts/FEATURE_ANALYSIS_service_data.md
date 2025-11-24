# Predictive Maintenance Feature Analysis
**Service Data Column Assessment**

Based on your service data quality report, here's an analysis of which columns are valuable for predictive maintenance modeling.

---

## 🎯 CRITICAL FEATURES (Must Have)

### 1. **Vehicle Identifiers**
- ✅ **VIN** - Vehicle identification (unique identifier)
- ✅ **License No_** - License plate
- ✅ **Model** - Vehicle model (important for model-specific patterns)
- ✅ **Model No_** - Model code
- ✅ **Make Code** - Manufacturer (should be mostly DAF)

**Why:** Essential for tracking individual vehicles and grouping by model type.

---

### 2. **Temporal Features (Service History)**
- ✅ **Payment Terms Code Due Date** - Service completion date (range: 2023-01-10 to 2025-10-01)
- ✅ **Completion Date** - When service was completed
- ✅ **Completion Time** - Time of completion
- ✅ **Last Shipment Date** - Parts delivery timing
- ✅ **Appointment Date** - Scheduled service date
- ✅ **Appointment Time** - Scheduled time

**Why:** Time between services is critical for predicting next maintenance need. These help calculate:
- Days since last service
- Service frequency patterns
- Seasonal maintenance trends
- Time-to-failure patterns

**Derived Features to Create:**
```python
# Days since last service
df['days_since_last_service'] = (current_date - df['Completion Date']).dt.days

# Service frequency (services per year)
df['service_frequency'] = df.groupby('VIN')['Completion Date'].transform('count')

# Average days between services
df['avg_days_between_service'] = df.groupby('VIN')['days_since_last_service'].transform('mean')
```

---

### 3. **Mileage Information**
- ✅ **Mileage** - Current mileage (appears to be in "License No_ Mileage" column - NEEDS PARSING)
- ✅ **Mileage At Order Creation** - Mileage when service was ordered

**Why:** Mileage is THE key predictor for maintenance needs. You need:
- Current mileage
- Mileage at last service
- Miles since last service
- Average miles per day

**Data Issue:** The column "License No_ Mileage" appears to be combined - you'll need to split these.

---

### 4. **Service Type & Work Performed**
- ✅ **Type** - Service line type (values: 0, 2, 4 based on your filter)
- ✅ **Description** - Service description (work performed)
- ✅ **Description 2** - Additional description (85% missing - maybe drop)
- ✅ **Posting Group** - Service category
- ✅ **Labor Type** - Type of labor performed
- ✅ **Make Code** - Related to part/service

**Why:** Knowing what type of service was performed helps predict:
- Which systems fail together
- Service patterns (preventive vs corrective)
- Cost patterns

---

### 5. **Financial Indicators**
- ✅ **Amount** - Service cost
- ✅ **Amount Including VAT** - Total cost
- ✅ **Unit Cost (LCY)** - Unit cost
- ✅ **Line Discount Amount** - Discounts applied
- ⚠️ **Profit _** - 60% missing (might be valuable if you can impute)

**Why:** Cost can indicate severity:
- High cost = major repair
- Low cost = routine maintenance
- Cost trends = degradation patterns

---

## 🔧 IMPORTANT FEATURES (Should Have)

### 6. **Vehicle Age & Registration**
- ✅ **Initial Registration** - When vehicle was first registered
- ⚠️ **Pickup Date** - 94% missing (DROP this)

**Derived Features:**
```python
# Vehicle age at service
df['vehicle_age_years'] = (df['Completion Date'] - df['Initial Registration']).dt.days / 365.25

# Age group
df['age_category'] = pd.cut(df['vehicle_age_years'], 
                            bins=[0, 3, 7, 12, 100], 
                            labels=['New', 'Mid', 'Old', 'Very Old'])
```

---

### 7. **Location & Customer**
- ✅ **Location Code** - Service location
- ✅ **Sell-to Customer No_** - Customer ID
- ⚠️ **Sell-to Customer Name** - Customer name (combined column)

**Why:** Different customers/locations may have different:
- Usage patterns (highway vs city)
- Maintenance schedules
- Driving conditions

---

### 8. **Service Flags & Indicators**
- ✅ **Customer is waiting** - Urgency indicator
- ✅ **Warranty Status Code** - Under warranty?
- ✅ **No_ of Warr_ Claims expected** - Warranty claims
- ✅ **Work Completed Status Code** - Completion status

**Why:** 
- Waiting = urgent/breakdown
- Warranty = recurring issues
- Status = service quality

---

## ⚠️ CONDITIONAL FEATURES (Maybe Useful)

### 9. **Vehicle Specs** (if consistent)
- ⚠️ **Vehicle Type** - 60% missing
- ✅ **Fuel Level** - If available
- ✅ **Battery Voltage** - If available
- ✅ **No_ of Cylinders Cylinder Capacity (ccm)** - Engine specs (combined column - NEEDS PARSING)
- ✅ **Transmission Type Code** - Transmission type

**Why:** Different vehicle configurations have different failure patterns.

**Issue:** Many of these are in combined columns or have high missing rates.

---

### 10. **Parts & Inventory**
- ✅ **Quantity** - Parts quantity
- ✅ **Qty_ to Invoice** - Quantities
- ✅ **Qty_ to Ship** - Parts shipped
- ✅ **No_** - Part/service line number

**Why:** 
- Quantity patterns = recurring issues
- Multiple parts = complex repairs

---

## ❌ FEATURES TO DROP

### High Missing Rate (>90%)
- ❌ **Pickup Date** (94% missing)
- ❌ **Pickup Date_year/month/day_of_week** (94% missing)
- ❌ **Text 4** (89% missing)
- ❌ **Description 2** (85% missing)

### Zero Variance (Constant Values)
- ❌ All columns with std = 0.0
- ❌ Columns where min = max

### Irrelevant for Prediction
- ❌ **Bill-to Address/Name/Contact** - Administrative
- ❌ **VAT Registration No_** - Tax info
- ❌ **Payment Terms** - Billing info
- ❌ **Currency** - Should be constant
- ❌ **Posting No_** - Internal reference

### Junk/Placeholder Columns
- ❌ **Text 2, Text 3, Text 5, Text 6** - Generic placeholders
- ❌ **Boolean 1, Boolean 2** - Unclear purpose
- ❌ **Integer 1-4, Decimal 1-2** - Generic fields
- ❌ **Extra Code 1-3** - Unclear purpose

---

## 🎨 FEATURE ENGINEERING RECOMMENDATIONS

### 1. **Time-Based Features**
```python
# Time since last service
df['days_since_last_service'] = df.groupby('VIN')['Completion Date'].diff().dt.days

# Service count (cumulative)
df['service_count'] = df.groupby('VIN').cumcount() + 1

# Month and day of week for seasonality
df['service_month'] = df['Completion Date'].dt.month
df['service_day_of_week'] = df['Completion Date'].dt.dayofweek

# Quarter
df['service_quarter'] = df['Completion Date'].dt.quarter

# Is winter? (more wear)
df['is_winter'] = df['service_month'].isin([11, 12, 1, 2]).astype(int)
```

---

### 2. **Mileage-Based Features**
```python
# Parse mileage from combined column
df['mileage'] = df['License No_ Mileage'].str.extract(r'(\d+)').astype(float)

# Miles since last service
df['miles_since_last_service'] = df.groupby('VIN')['mileage'].diff()

# Average miles per day
df['avg_miles_per_day'] = df['miles_since_last_service'] / df['days_since_last_service']

# Mileage at service intervals
df['mileage_at_service'] = df.groupby('VIN')['mileage'].shift(1)
```

---

### 3. **Cost-Based Features**
```python
# Average service cost
df['avg_service_cost'] = df.groupby('VIN')['Amount'].transform('mean')

# Cost deviation (unusually expensive = major issue)
df['cost_deviation'] = df['Amount'] - df['avg_service_cost']

# Is expensive service? (top 25%)
df['is_expensive'] = (df['Amount'] > df['Amount'].quantile(0.75)).astype(int)

# Cost trend (increasing costs = degradation)
df['cost_trend'] = df.groupby('VIN')['Amount'].apply(lambda x: x.rolling(3).mean())
```

---

### 4. **Service Pattern Features**
```python
# Service type frequency
df['service_type_count'] = df.groupby(['VIN', 'Type']).cumcount()

# Most common service
df['most_common_service'] = df.groupby('VIN')['Description'].transform(
    lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown'
)

# Warranty flag
df['is_warranty'] = df['Warranty Status Code'].notna().astype(int)

# Emergency service (customer waiting)
df['is_emergency'] = df['Customer is waiting'].notna().astype(int)
```

---

### 5. **Vehicle Age Features**
```python
# Vehicle age at service
df['vehicle_age_years'] = (
    df['Completion Date'] - pd.to_datetime(df['Initial Registration'])
).dt.days / 365.25

# Age category
df['age_category'] = pd.cut(
    df['vehicle_age_years'],
    bins=[0, 3, 7, 12, 100],
    labels=['New', 'Mid-Age', 'Old', 'Very Old']
)

# Is new vehicle? (first 2 years = break-in period)
df['is_new_vehicle'] = (df['vehicle_age_years'] < 2).astype(int)
```

---

### 6. **Aggregated Historical Features**
```python
# For each vehicle, calculate:
# - Total services in last 6 months
# - Total services in last 12 months  
# - Average cost last 6 months
# - Average days between services
# - Most recent service type

df_features = df.groupby('VIN').agg({
    'Completion Date': ['count', 'max', 'min'],
    'Amount': ['sum', 'mean', 'std'],
    'Mileage': ['max', 'min'],
    'Type': lambda x: x.mode()[0] if len(x.mode()) > 0 else None
})
```

---

## 🎯 RECOMMENDED FEATURE SET FOR MODELING

### **Core Features (15-20 columns)**

#### Vehicle Info:
1. VIN
2. Model
3. Vehicle_age_years
4. Age_category

#### Service Temporal:
5. Days_since_last_service
6. Service_count (cumulative)
7. Service_frequency (per year)
8. Avg_days_between_service
9. Service_month
10. Is_winter

#### Mileage:
11. Current_mileage
12. Miles_since_last_service
13. Avg_miles_per_day
14. Total_mileage_driven

#### Service Characteristics:
15. Service_type (Type column)
16. Service_cost (Amount)
17. Is_expensive_service
18. Is_warranty
19. Is_emergency

#### Location:
20. Location_code

---

## 📊 TARGET VARIABLE OPTIONS

Depending on what you want to predict:

### Option 1: **Time to Next Service** (Regression)
```python
# Target: Days until next service
df['target_days_to_next_service'] = df.groupby('VIN')['Completion Date'].shift(-1) - df['Completion Date']
df['target_days_to_next_service'] = df['target_days_to_next_service'].dt.days
```

### Option 2: **Will Need Service Soon?** (Classification)
```python
# Target: Will need service in next 30 days?
df['target_needs_service_30d'] = (df['target_days_to_next_service'] <= 30).astype(int)
```

### Option 3: **Service Type Prediction** (Multi-class)
```python
# Target: What type of service will be needed next?
df['target_next_service_type'] = df.groupby('VIN')['Type'].shift(-1)
```

### Option 4: **High Cost Service?** (Classification)
```python
# Target: Will next service be expensive? (>75th percentile)
threshold = df['Amount'].quantile(0.75)
df['target_high_cost'] = (df['Amount'] > threshold).astype(int)
```

---

## 🚨 DATA QUALITY ISSUES TO FIX

### 1. **Combined Columns** (MUST SPLIT)
These columns contain multiple fields merged together:
- `License No_ Mileage` → Split into License and Mileage
- `No_ of Cylinders Cylinder Capacity (ccm)` → Split into cylinders and capacity
- `Document Type Document No_` → Split these
- `Sell-to Customer No_ Type` → Split these

### 2. **Date Issues**
- Many dates showing `1753-01-01` or `1970-01-01` = SQL NULL dates
- Need to replace with actual NaN

### 3. **Missing Values**
- **Pickup Date**: 94% missing → DROP
- **Vehicle Type**: 60% missing → DROP or impute based on Model
- **Profit %**: 60% missing → DROP (not critical for maintenance)

### 4. **Only 101 Records After Deduplication**
⚠️ **CRITICAL ISSUE:** You started with 2,345 records but only have 101 unique records after removing duplicates!

**Possible causes:**
- Your query is extracting the same service records multiple times
- Service lines are repeating
- Join logic creating duplicates

**Investigation needed:**
```python
# Check what made records duplicate
df_original = pd.read_csv('service_data.csv')
print(f"Original: {len(df_original)}")
print(f"Unique on Document No_: {df_original['Document No_'].nunique()}")
print(f"Unique on Line No_: {df_original['Line No_'].nunique()}")
print(f"Unique on VIN: {df_original['VIN'].nunique()}")
```

---

## 📋 RECOMMENDED DATA PREPARATION PIPELINE

### Step 1: **Parse Combined Columns**
```python
# Split License No_ and Mileage
df[['license_no', 'mileage']] = df['License No_ Mileage'].str.split(expand=True, n=1)
df['mileage'] = pd.to_numeric(df['mileage'], errors='coerce')

# Split Document Type and Document No_
df[['document_type', 'document_no']] = df['Document Type Document No_'].str.split(expand=True, n=1)

# Split Customer No_ and Type
df[['customer_no', 'service_type']] = df['Sell-to Customer No_ Type'].str.split(expand=True, n=1)
```

### Step 2: **Handle Date Columns**
```python
# Replace SQL null dates with NaN
date_columns = ['Completion Date', 'Appointment Date', 'Initial Registration']
for col in date_columns:
    df[col] = pd.to_datetime(df[col], errors='coerce')
    df.loc[df[col].dt.year < 1900, col] = pd.NaT
```

### Step 3: **Create Temporal Features**
```python
# Sort by VIN and date
df = df.sort_values(['VIN', 'Completion Date'])

# Days since last service
df['days_since_last_service'] = df.groupby('VIN')['Completion Date'].diff().dt.days

# Service sequence number
df['service_number'] = df.groupby('VIN').cumcount() + 1

# Time features
df['service_month'] = df['Completion Date'].dt.month
df['service_quarter'] = df['Completion Date'].dt.quarter
df['service_day_of_week'] = df['Completion Date'].dt.dayofweek
```

### Step 4: **Create Mileage Features**
```python
# Mileage since last service
df['miles_since_last_service'] = df.groupby('VIN')['mileage'].diff()

# Average daily mileage
df['avg_daily_miles'] = df['miles_since_last_service'] / df['days_since_last_service']

# Total mileage driven
df['total_miles_driven'] = df.groupby('VIN')['miles_since_last_service'].cumsum()
```

### Step 5: **Create Cost Features**
```python
# Rolling average cost (last 3 services)
df['rolling_avg_cost'] = df.groupby('VIN')['Amount'].transform(
    lambda x: x.rolling(3, min_periods=1).mean()
)

# Cost change from previous service
df['cost_change'] = df.groupby('VIN')['Amount'].diff()

# Is high cost service?
df['is_high_cost'] = (df['Amount'] > df['Amount'].quantile(0.75)).astype(int)
```

### Step 6: **Create Target Variable**
```python
# For predicting days to next service
df['target_days_to_next_service'] = (
    df.groupby('VIN')['Completion Date'].shift(-1) - df['Completion Date']
).dt.days

# For classification: needs service soon?
df['target_needs_service_30d'] = (df['target_days_to_next_service'] <= 30).astype(int)
```

### Step 7: **Drop Unnecessary Columns**
```python
drop_cols = [
    # High missing
    'Pickup Date', 'Description 2', 'Profit _', 'Vehicle Type',
    
    # Administrative
    'Bill-to Name', 'Bill-to Address', 'VAT Registration No_',
    'Payment Terms Code', 'Currency Code',
    
    # Generic placeholders
    'Text 2', 'Text 3', 'Text 4', 'Text 5', 'Text 6',
    'Integer 1', 'Integer 2', 'Integer 3', 'Integer 4',
    'Decimal 1', 'Decimal 2', 'Boolean 1', 'Boolean 2',
    'Extra Code 1', 'Extra Code 2', 'Extra Code 3',
    
    # Zero variance
    # (check for these in your data)
]

df = df.drop(columns=drop_cols, errors='ignore')
```

---

## 🎯 FINAL RECOMMENDED FEATURE LIST (30-40 features)

### **Identifiers (3)**
1. VIN
2. Model
3. Location_code

### **Temporal (8)**
4. Days_since_last_service
5. Service_number (sequence)
6. Service_month
7. Service_quarter
8. Service_day_of_week
9. Is_winter
10. Vehicle_age_years
11. Age_category

### **Mileage (4)**
12. Current_mileage
13. Miles_since_last_service
14. Avg_daily_miles
15. Total_miles_driven

### **Service Characteristics (8)**
16. Service_type (Type column)
17. Service_description (cleaned)
18. Posting_group
19. Labor_type
20. Quantity
21. Is_warranty
22. Is_emergency
23. Work_completed_status

### **Financial (5)**
24. Service_cost (Amount)
25. Rolling_avg_cost
26. Cost_change
27. Is_high_cost
28. Unit_cost

### **Aggregated History (5-10)**
29. Service_frequency (services per year)
30. Avg_days_between_services
31. Total_services_6mo
32. Total_services_12mo
33. Avg_cost_6mo
34. Most_common_service_type
35. Has_recent_warranty_claim

### **Target Variable (1)**
36. Target_days_to_next_service (or needs_service_30d)

---

## ⚡ NEXT STEPS

### 1. **Fix Duplicates Issue**
First priority - figure out why you only have 101 unique records from 2,345.

### 2. **Parse Combined Columns**
Split all the merged columns to get proper mileage, customer, etc.

### 3. **Create Feature Engineering Script**
Build all the temporal, mileage, and cost features.

### 4. **Handle Missing Values**
- Drop high-missing columns (>90%)
- Impute strategic columns (e.g., vehicle type based on model)
- Keep some NaNs as features (e.g., missing_warranty_status)

### 5. **Create Final Dataset**
- One row per service record
- 30-40 engineered features
- Target variable (days to next service)
- Ready for modeling

---

## 💡 KEY INSIGHTS

**Good news:**
✅ You have critical date/time information
✅ You have mileage data (needs parsing)
✅ You have cost information
✅ You have service type classifications
✅ Date range is good (2023-2025)

**Issues to address:**
⚠️ Only 101 unique records (investigate duplicates)
⚠️ Combined columns need splitting
⚠️ Many administrative columns to drop
⚠️ High missing rates in some columns
⚠️ SQL null dates (1753, 1970) to handle

**Bottom line:** You have the core data needed for predictive maintenance, but significant cleaning required before modeling!

---

Want me to create a feature engineering script that handles all of this? 🚀
