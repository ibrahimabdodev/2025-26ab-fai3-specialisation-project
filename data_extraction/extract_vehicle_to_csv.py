"""
Simple script to extract vehicle data filtered by VINs and save to CSV.
"""
import pandas as pd
import pyodbc
import os
from datetime import datetime

# Database connection settings
# Update these with your actual connection details
SERVER = 'your_server_name'
DATABASE = 'Incadea_BC_NL_Accept'
USERNAME = 'your_username'
PASSWORD = 'your_password'

# Or use Windows Authentication
USE_WINDOWS_AUTH = True

# VIN file path
VIN_FILE = '/mnt/user-data/uploads/combined_fleet_VIN.csv'

# SQL Query
QUERY = """
SELECT	
	  v.[VIN] as [VIN],
      v.[Vehicle Status],	
      CASE WHEN v.[Make Code] = 'DAF' AND v.Model LIKE '% %'THEN SUBSTRING(v.[Model], 0, CHARINDEX(' ', v.[Model])) 	
	  WHEN v.[Make Code] = 'DAF' AND v.Model NOT LIKE '% %' AND v.Model <> ''THEN LEFT(v.[Model], 2)
	  WHEN v.[Make Code] = 'DAF' AND v.Model = '' THEN LEFT(v.[Model No_], 2)
	  ELSE v.[Model] END [Model],
      v.[Model No_],	
      l.[Name] [Location],	
      v.[Make Code],	
      v.[Variant Code],	
      CONCAT('003~',v.[Customer No_]) [Customer No_],	
      v.[License No_],	
      CAST(v.[Mileage] AS decimal (16,2)) [Mileage],	
      CASE WHEN YEAR(v.[Prod_ Year]) = 1753 THEN NULL ELSE v.[Prod_ Year] END AS [Prod_ Year],	
	  CASE WHEN v.[Initial Registration] <  v.[Initial Registration]  AND YEAR(v.[Initial Registration]) <> 1753 THEN v.[Initial Registration] 
	  WHEN YEAR(v.[Date 1]) <> 1753 AND v.[Date 1] < v.[Initial Registration] THEN v.[Date 1] 
	  WHEN YEAR(v.[Date 1]) = 1753 AND YEAR(v.[Initial Registration]) <> 1753 THEN v.[Initial Registration] 
	  WHEN v.[Date 1] = v.[Initial Registration] THEN v.[Date 1] 
	  WHEN YEAR(v.[Date 1]) <> 1753 AND YEAR(v.[Initial Registration]) = 1753 THEN v.[Date 1] 
	  WHEN YEAR(v.[Date 1]) <> 1753 AND YEAR(v.[Initial Registration]) <> 1753 AND v.[Initial Registration] < v.[Date 1] THEN v.[Initial Registration]
	  ELSE v.[Date 1] END [Initial Registration],
	  v.[Model Code],
	  v.[Engine Type Code],
	  a.[CVM Axle Type Code],
	  a.[CVM Fleet Number],
	  v.[Fabrication Code],
	  vo.[Description] AS Colour,
	  vc.[CVM Cabin Type Code] AS [Cabin Type Code]
  FROM [Incadea_BC_NL_Accept].dbo.[TB TTS$Vehicle] v WITH (NOLOCK)	
  LEFT JOIN [Incadea_BC_NL_Accept].dbo.[TB TTS$Vehicle$de84e698-3b09-458e-8633-c2e4966ff492] vc on v.VIN = vc.VIN	
  LEFT JOIN [Incadea_BC_NL_Accept].dbo.[TB TTS$Location] l on v.[Location Code] = l.Code	
  LEFT JOIN [Incadea_BC_NL_Accept].dbo.[TB TTS$Vehicle Option] vo on v.VIN = vo.VIN and [Option Type] = 1	
  LEFT JOIN [Incadea_BC_NL_Accept].[dbo].[TB TTS$Vehicle$de84e698-3b09-458e-8633-c2e4966ff492] a WITH (NOLOCK) on v.VIN = a.VIN	
  LEFT JOIN (	
      select [Serial No_],MAX([Expected Receipt Date]) [Expected Receipt Date]	
      from (	
          select [Serial No_], p.[Expected Receipt Date], l.[Posting Group],l.[Description]	
          from [Incadea_BC_NL_Accept].[dbo].[TB TTS$Purchase Header] p	
          left join [Incadea_BC_NL_Accept].[dbo].[TB TTS$Purchase Line] l WITH (NOLOCK) on p.No_ = l.[Document No_]	
          where l.[Posting Group] = 'NEW TRUCK' 	
          union all	
          select [Serial No_], p.[Expected Receipt Date], l.[Posting Group],l.[Description]	
          from [Incadea_BC_NL_Accept].[dbo].[TB TTS$Archived Purchase Header] p	
          left join [Incadea_BC_NL_Accept].[dbo].[TB TTS$Archived Purchase Line] l WITH (NOLOCK) on p.No_ = l.[Document No_]	
          where l.[Posting Group] = 'NEW TRUCK'	
      ) sub	
      where LEN([Serial No_]) > 1 	
      group by [Serial No_]	
  ) e on v.[VIN] = e.[Serial No_]
  WHERE v.[VIN] IN ({vin_list})
"""

def load_vins(vin_file_path):
    """Load VINs from CSV file."""
    print(f"Loading VINs from {vin_file_path}...")
    df_vins = pd.read_csv(vin_file_path)
    
    # Get VIN column (first column or column named 'VIN')
    vin_column = 'VIN' if 'VIN' in df_vins.columns else df_vins.columns[0]
    vins = df_vins[vin_column].dropna().unique().tolist()
    
    print(f"Loaded {len(vins)} unique VINs")
    return vins

def build_query(vins):
    """Build query with VIN filter."""
    vin_string = ",".join([f"'{vin}'" for vin in vins])
    query = QUERY.format(vin_list=vin_string)
    return query

def connect_to_database():
    """Create database connection."""
    print("Connecting to database...")
    
    if USE_WINDOWS_AUTH:
        connection_string = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={SERVER};'
            f'DATABASE={DATABASE};'
            f'Trusted_Connection=yes;'
        )
    else:
        connection_string = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={SERVER};'
            f'DATABASE={DATABASE};'
            f'UID={USERNAME};'
            f'PWD={PASSWORD};'
        )
    
    conn = pyodbc.connect(connection_string)
    print("Connected successfully!")
    return conn

def extract_and_save():
    """Main extraction function."""
    try:
        # Load VINs
        vins = load_vins(VIN_FILE)
        
        # Build query
        query = build_query(vins)
        
        # Connect to database
        conn = connect_to_database()
        
        # Execute query
        print("Executing query (this may take a minute)...")
        start_time = datetime.now()
        df = pd.read_sql(query, conn)
        elapsed = (datetime.now() - start_time).total_seconds()
        
        print(f"\n✓ Extracted {len(df):,} records in {elapsed:.2f} seconds")
        
        # Close connection
        conn.close()
        
        # Show sample
        print("\nFirst 5 records:")
        print(df.head())
        
        print(f"\nData shape: {df.shape}")
        print(f"Columns: {len(df.columns)}")
        
        # Save to CSV
        output_dir = "/mnt/user-data/outputs"
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"{output_dir}/vehicle_data_filtered_{timestamp}.csv"
        
        print(f"\nSaving to CSV...")
        df.to_csv(output_file, index=False)
        
        file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
        print(f"✓ Saved to: {output_file}")
        print(f"  File size: {file_size_mb:.2f} MB")
        
        # Summary
        print("\n" + "="*60)
        print("EXTRACTION COMPLETE")
        print("="*60)
        print(f"Records extracted: {len(df):,}")
        print(f"VINs filtered: {len(vins)}")
        print(f"Output file: {output_file}")
        
        return output_file
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise

if __name__ == "__main__":
    print("="*60)
    print("VEHICLE DATA EXTRACTION (VIN FILTERED)")
    print("="*60)
    print()
    
    # Update connection settings above before running!
    print("⚠️  Make sure to update connection settings at the top of this script!")
    print()
    
    output_file = extract_and_save()
