#!/usr/bin/env python3
"""
Standalone script to parse service history and merge with vehicle data
Run this from command line instead of Jupyter to avoid memory issues
"""

import pandas as pd
import re
from pathlib import Path
import gc
import sys

# Configuration
RPT_PATH = "/home/nils/Documents/data_trucks/data/data_with_no_device/service_data_unfiltered.rpt"
VEHICLE_PATH = "/home/nils/Documents/data_trucks/data/data_with_no_device/vehicle_data_unfiltered.csv"
OUTPUT_PATH = "/home/nils/Documents/data_trucks/data/combined_service_vehicle.parquet"

# Selected columns (paste from your notebook)
SELECTED_COLUMNS = [
    'VIN', 'License No_', 'Model', 'Model No_', 'Model Code', 'Make Code',
    'Vehicle Type Code', 'Vehicle Category Code', 'Labor Type',
    'Engine Type Code', 'Engine No_', 'Power (kW)', 'Power (hp)',
    'Transmission Type Code', 'No_ of Axles', 'Prod_ Year', 'Initial Registration',
    'Mileage', 'Mileage At Order Creation', 'Running Time',
    'timestamp', 'Document Type', 'No_', 'Order Date', 'Posting Date', 'Creation Date',
    'Shipment Date', 'Pickup Date', 'Completion Date',
    'Description', 'Description 2', 'Type', 'Service Posting Group',
    'Gen_ Prod_ Posting Group', 'Task Type', 'Work Status Code',
    'Status Code', 'Service Job No_',
    'Quantity', 'Unit Price', 'Unit Cost', 'Unit Cost (LCY)',
    'Amount', 'Amount Including VAT', 'Line Discount Amount',
    'Sell-to Customer No_', 'Sell-to Customer Name', 'Location Code',
    'Service Advisor No_', 'Created by User ID',
    'Document Chain No_', 'Unit of Measure', 'Data Make Code',
    'Time of Order', 'Completion Time', 'Gen_ Bus_ Posting Group'
]

print("="*80)
print("STANDALONE SERVICE HISTORY PARSER")
print("="*80)

# Step 1: Get column structure
print("\nStep 1: Reading column structure...")
with open(RPT_PATH, 'r', encoding='utf-8-sig') as f:
    header_line = f.readline().strip()
    separator_line = f.readline().strip()

dash_groups = [(m.start(), m.end()) for m in re.finditer(r'-+', separator_line)]
column_names = [header_line[start:end].strip() for start, end in dash_groups]

print(f"  Total columns in file: {len(column_names)}")

# Get positions for selected columns
selected_indices = []
selected_positions = []
selected_names = []

for col in SELECTED_COLUMNS:
    if col in column_names:
        idx = column_names.index(col)
        selected_indices.append(idx)
        selected_positions.append(dash_groups[idx])
        selected_names.append(col)

print(f"  Selected columns: {len(selected_names)}")
print(f"  Memory reduction: ~{(1 - len(selected_names)/len(column_names))*100:.0f}%")

# Step 2: Parse service history in chunks, write to temp parquet files
print("\nStep 2: Parsing service history (streaming to disk)...")

output_dir = Path(OUTPUT_PATH).parent
temp_files = []
chunk_size = 150000
chunk_num = 0
rows_total = 0

with open(RPT_PATH, 'r', encoding='utf-8-sig') as f:
    # Skip header and separator
    f.readline()
    f.readline()
    
    chunk_data = []
    for line in f:
        if len(line.strip()) == 0:
            continue
        
        # Extract selected columns only
        row = [line[start:end].strip() for start, end in selected_positions]
        chunk_data.append(row)
        rows_total += 1
        
        # Write chunk to disk when full
        if len(chunk_data) >= chunk_size:
            chunk_df = pd.DataFrame(chunk_data, columns=selected_names)
            
            temp_file = output_dir / f"_temp_service_chunk_{chunk_num:03d}.parquet"
            chunk_df.to_parquet(temp_file, index=False)
            temp_files.append(temp_file)
            
            print(f"  Chunk {chunk_num}: {rows_total:,} rows processed -> {temp_file.name}")
            
            chunk_data = []
            chunk_num += 1
            
            # Force garbage collection
            del chunk_df
            gc.collect()
    
    # Write remaining data
    if chunk_data:
        chunk_df = pd.DataFrame(chunk_data, columns=selected_names)
        temp_file = output_dir / f"_temp_service_chunk_{chunk_num:03d}.parquet"
        chunk_df.to_parquet(temp_file, index=False)
        temp_files.append(temp_file)
        print(f"  Chunk {chunk_num}: {rows_total:,} rows processed -> {temp_file.name}")
        del chunk_df
        gc.collect()

print(f"\n  Total: {rows_total:,} rows in {len(temp_files)} chunks")

# Step 3: Load vehicle data
print("\nStep 3: Loading vehicle data...")
vd = pd.read_csv(VEHICLE_PATH)
print(f"  Vehicle data: {len(vd):,} rows × {len(vd.columns)} columns")

# Step 4: Process each chunk, merge with vehicle data, write output
print("\nStep 4: Merging chunks with vehicle data...")

output_chunks = []

for i, temp_file in enumerate(temp_files):
    print(f"  Processing chunk {i+1}/{len(temp_files)}...")
    
    # Load service chunk
    service_chunk = pd.read_parquet(temp_file)
    
    # Merge with vehicle by VIN
    merged = service_chunk.merge(vd, on='VIN', how='left', suffixes=('_service', '_vehicle'), indicator=True)
    vin_matches = (merged['_merge'] == 'both').sum()
    
    # For unmatched, try License
    unmatched = service_chunk[merged['_merge'] == 'left_only'].copy()
    if len(unmatched) > 0:
        license_merged = unmatched.merge(vd, on='License No_', how='left', suffixes=('_service', '_vehicle'))
        license_matched = license_merged[license_merged['VIN_vehicle'].notna()].copy()
        
        # Combine
        vin_matched = merged[merged['_merge'] == 'both'].copy()
        vin_matched.drop('_merge', axis=1, inplace=True)
        
        combined_chunk = pd.concat([vin_matched, license_matched], ignore_index=True)
        
        license_count = len(license_matched)
    else:
        combined_chunk = merged[merged['_merge'] == 'both'].copy()
        combined_chunk.drop('_merge', axis=1, inplace=True)
        license_count = 0
    
    # Add link method
    combined_chunk['link_method'] = 'VIN'
    if license_count > 0:
        combined_chunk.loc[combined_chunk.index[-license_count:], 'link_method'] = 'License'
    
    print(f"    Linked: {len(combined_chunk):,} (VIN: {vin_matches:,}, License: {license_count:,})")
    
    # Write output chunk
    output_chunk_file = output_dir / f"_temp_output_chunk_{i:03d}.parquet"
    combined_chunk.to_parquet(output_chunk_file, index=False)
    output_chunks.append(output_chunk_file)
    
    # Cleanup
    del service_chunk, merged, combined_chunk
    gc.collect()

# Step 5: Combine all output chunks into final file
print("\nStep 5: Combining all chunks into final file...")

final_df = pd.concat([pd.read_parquet(f) for f in output_chunks], ignore_index=True)

print(f"  Final dataset: {len(final_df):,} rows × {len(final_df.columns)} columns")
print(f"  Memory: {final_df.memory_usage(deep=True).sum() / (1024**2):.1f} MB")

# Save final output
print(f"\nSaving to: {OUTPUT_PATH}")
final_df.to_parquet(OUTPUT_PATH, index=False, compression='snappy')

file_size = Path(OUTPUT_PATH).stat().st_size / (1024**2)
print(f"  File size: {file_size:.1f} MB")

# Cleanup temporary files
print("\nCleaning up temporary files...")
for temp_file in temp_files + output_chunks:
    temp_file.unlink()
    print(f"  Deleted: {temp_file.name}")

print("\n" + "="*80)
print("COMPLETE!")
print("="*80)
print(f"\nOutput: {OUTPUT_PATH}")
print(f"Rows: {len(final_df):,}")
print(f"Coverage: {len(final_df) / rows_total * 100:.1f}%")
print("\nYou can now load this file in Jupyter with:")
print(f"  df = pd.read_parquet('{OUTPUT_PATH}')")
