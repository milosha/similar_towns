import pandas as pd

# Excel file path
EXCEL_FILE = 'data/EU-27-LAU-2024-NUTS-2024.xlsx'

# Columns to load
COLUMNS_TO_LOAD = [
    'LAU NAME NATIONAL',
    'LAU NAME LATIN',
    'POPULATION',
    'CITY NAME'
]

# List of sheets to load - comment out the ones you don't need
SHEETS_TO_LOAD = [
    # 'File_info',
    # 'Overview',
    # 'Overview_Population',
    'BE',
    'BG',
    'CZ',
    'DK',
    'DE',
    'EE',
    'IE',
    'EL',
    'ES',
    'FR',
    'HR',
    'IT',
    'CY',
    'LV',
    'LT',
    'LU',
    'HU',
    'MT',
    'NL',
    'AT',
    'PL',
    'PT',
    'RO',
    'SI',
    'SK',
    'FI',
    'SE',
    'LI',
    'NO',
    'CH',
    'MK',
    'TR',
]


def load_sheets():
    """Load the selected sheets from the Excel file with only specified columns."""
    print("\n" + "="*70)
    print("STEP 1: Loading Excel data")
    print("="*70)
    print(f"File: {EXCEL_FILE}")
    print(f"Sheets to load: {len(SHEETS_TO_LOAD)}")
    print(f"Columns to extract: {', '.join(COLUMNS_TO_LOAD)}")
    print("\nReading Excel file (this may take a moment)...")

    # Read only the selected sheets with specified columns
    all_sheets = pd.read_excel(EXCEL_FILE, sheet_name=SHEETS_TO_LOAD, usecols=COLUMNS_TO_LOAD)

    total_rows_loaded = sum(len(df) for df in all_sheets.values())
    print(f"✓ Successfully loaded {len(all_sheets)} sheets with {total_rows_loaded:,} total rows")

    print("\n" + "="*70)
    print("STEP 2: Combining sheets and adding country codes")
    print("="*70)

    # Combine them and add country code
    dfs = []
    for name, df in all_sheets.items():
        df = df.copy()
        df['COUNTRY'] = name  # Add country code as a column
        dfs.append(df)
        print(f"  {name}: {len(df):,} rows")

    # Combine all sheets into one dataframe
    combined_df = pd.concat(dfs, ignore_index=True)
    print(f"\n✓ Combined into single dataframe: {len(combined_df):,} rows × {len(combined_df.columns)} columns")

    print("\n" + "="*70)
    print("STEP 3: Converting population to numeric")
    print("="*70)

    # Convert POPULATION to numeric, handling any non-numeric values
    before_conversion = combined_df['POPULATION'].dtype
    combined_df['POPULATION'] = pd.to_numeric(combined_df['POPULATION'], errors='coerce')
    null_count = combined_df['POPULATION'].isna().sum()
    valid_count = combined_df['POPULATION'].notna().sum()
    print(f"  Original dtype: {before_conversion}")
    print(f"  New dtype: {combined_df['POPULATION'].dtype}")
    print(f"  Valid population values: {valid_count:,}")
    print(f"  Null/invalid values: {null_count:,}")
    if valid_count > 0:
        print(f"  Population range: {combined_df['POPULATION'].min():,.0f} - {combined_df['POPULATION'].max():,.0f}")
        print(f"  Mean population: {combined_df['POPULATION'].mean():,.0f}")

    print("\n" + "="*70)
    print("STEP 4: Creating LAU NAME INT column")
    print("="*70)
    print("Comparing national and latin names (case-insensitive, trimmed)...")

    # Create LAU NAME INT column
    # If national name differs from latin name (comparing lowercase and stripped), use latin name
    # Otherwise, leave empty
    def get_int_name(row):
        national = str(row['LAU NAME NATIONAL']).lower().strip() if pd.notna(row['LAU NAME NATIONAL']) else ''
        latin = str(row['LAU NAME LATIN']).lower().strip() if pd.notna(row['LAU NAME LATIN']) else ''

        if national != latin and latin != '':
            return row['LAU NAME LATIN']
        else:
            return ''

    combined_df['LAU NAME INT'] = combined_df.apply(get_int_name, axis=1)
    different_names_count = (combined_df['LAU NAME INT'] != '').sum()
    print(f"✓ LAUs with different national/latin names: {different_names_count:,} ({different_names_count/len(combined_df)*100:.1f}%)")

    print("\n" + "="*70)
    print("STEP 5: Creating BELONGS TO CITY column")
    print("="*70)
    print("Identifying LAUs that belong to larger cities...")

    # Create BELONGS TO CITY column
    # True if CITY NAME is not null and different from LAU NAME NATIONAL
    def belongs_to_city(row):
        if pd.isna(row['CITY NAME']) or row['CITY NAME'] == '':
            return False

        national = str(row['LAU NAME NATIONAL']).lower().strip() if pd.notna(row['LAU NAME NATIONAL']) else ''
        city = str(row['CITY NAME']).lower().strip()

        return national != city

    combined_df['BELONGS TO CITY'] = combined_df.apply(belongs_to_city, axis=1)
    belongs_count = combined_df['BELONGS TO CITY'].sum()
    print(f"✓ LAUs belonging to a city: {belongs_count:,} ({belongs_count/len(combined_df)*100:.1f}%)")

    print("\n" + "="*70)
    print("STEP 6: Creating city aggregate rows")
    print("="*70)
    print("Grouping LAUs by city and creating aggregate population rows...")

    # Add IS CITY column - initially False for all existing LAU rows
    combined_df['IS CITY'] = False

    # Create aggregate city rows
    # Group LAUs that belong to cities and create summary rows for each city
    city_laus = combined_df[combined_df['BELONGS TO CITY'] == True].copy()

    if len(city_laus) > 0:
        # Group by CITY NAME and COUNTRY
        city_groups = city_laus.groupby(['CITY NAME', 'COUNTRY'])
        unique_cities = len(city_groups)
        print(f"  Found {unique_cities} unique cities across {len(city_laus):,} LAUs")

        city_rows = []
        for (city_name, country), group in city_groups:
            total_pop = group['POPULATION'].sum()
            city_row = {
                'LAU NAME NATIONAL': city_name,
                'LAU NAME LATIN': city_name,
                'POPULATION': total_pop,
                'CITY NAME': city_name,
                'COUNTRY': country,
                'LAU NAME INT': city_name,
                'BELONGS TO CITY': False,  # Cities themselves don't belong to another city
                'IS CITY': True
            }
            city_rows.append(city_row)

        # Create dataframe from city rows and append to main dataframe
        if city_rows:
            city_df = pd.DataFrame(city_rows)
            rows_before = len(combined_df)
            combined_df = pd.concat([combined_df, city_df], ignore_index=True)
            rows_after = len(combined_df)
            print(f"✓ Added {rows_after - rows_before} city aggregate rows")
            print(f"  Total rows now: {rows_after:,}")

    print("\n" + "="*70)
    print("STEP 7: Creating population bucket columns")
    print("="*70)
    print("Bucket structure:")
    print("  - N/A: null population")
    print("  - < 5000: population under 5,000")
    print("  - 5000-9999: 5k-10k")
    print("  - 10k increments: 10k-1M (e.g., 10000-19999, 20000-29999, ...)")
    print("  - 100k increments: 1M+ (e.g., 1000000-1099999, 1100000-1199999, ...)")

    # Create population bucket columns
    def get_bucket(pop):
        """Calculate bucket label and ID based on population."""
        if pd.isna(pop):
            return ("N/A", 0)

        pop = int(pop)

        if pop < 5000:
            return ("< 5000", 1)
        elif pop < 10000:
            return ("5000-9999", 2)
        elif pop < 1000000:
            # Buckets of 10k from 10k to 1M
            bucket_start = (pop // 10000) * 10000
            bucket_end = bucket_start + 9999
            bucket_id = 3 + (pop // 10000) - 1
            return (f"{bucket_start}-{bucket_end}", bucket_id)
        else:
            # Buckets of 100k from 1M onwards
            bucket_start = (pop // 100000) * 100000
            bucket_end = bucket_start + 99999
            # ID continues from where 10k buckets left off
            # Last 10k bucket: 990000-999999 with id = 3 + 99 - 1 = 101
            # First 100k bucket: 1000000-1099999 with id = 102
            bucket_id = 102 + (pop // 100000) - 10
            return (f"{bucket_start}-{bucket_end}", bucket_id)

    bucket_data = combined_df['POPULATION'].apply(get_bucket)
    combined_df['BUCKET10K'] = bucket_data.apply(lambda x: x[0])
    combined_df['BUCKET10KID'] = bucket_data.apply(lambda x: x[1])

    # Show bucket statistics
    unique_buckets = combined_df['BUCKET10K'].nunique()
    print(f"\n✓ Created bucket columns")
    print(f"  Unique buckets: {unique_buckets}")
    bucket_value_counts = combined_df['BUCKET10K'].value_counts()
    print(f"  Most common bucket: '{bucket_value_counts.index[0]}' with {bucket_value_counts.iloc[0]:,} LAUs")

    print("\n" + "="*70)
    print("DATA PROCESSING COMPLETE")
    print("="*70)
    print(f"Final dataframe: {len(combined_df):,} rows × {len(combined_df.columns)} columns")
    print(f"Columns: {', '.join(combined_df.columns)}")

    return combined_df


if __name__ == '__main__':
    # Load all selected sheets
    df = load_sheets()

    print("\n" + "="*70)
    print("SUMMARY STATISTICS")
    print("="*70)

    is_city_count = df[df['IS CITY'] == True].shape[0]

    # Quick summary
    print(f"\nDataframe overview:")
    print(f"  Total entries: {len(df):,}")
    print(f"  - Regular LAUs: {len(df) - is_city_count:,}")
    print(f"  - City aggregates: {is_city_count:,}")
    print(f"  Countries: {df['COUNTRY'].nunique()}")
    print(f"  Population range: {df['POPULATION'].min():,.0f} - {df['POPULATION'].max():,.0f}")

    print(f"\nBucket distribution summary:")
    bucket_counts = df.groupby(['BUCKET10KID', 'BUCKET10K']).size().reset_index(name='count')
    bucket_counts = bucket_counts.sort_values('BUCKET10KID')
    print(f"  Total unique buckets: {len(bucket_counts)}")
    print(f"\nTop 10 buckets by count:")
    top_buckets = bucket_counts.nlargest(10, 'count')
    for idx, row in top_buckets.iterrows():
        print(f"  {row['BUCKET10K']:20s} - {row['count']:5,} LAUs")

    # Filter out N/A and < 5000 populations
    print(f"\n" + "="*70)
    print("STEP 8: Filtering and exporting data")
    print("="*70)
    print("Filtering criteria:")
    print("  - Exclude: BUCKET10K = 'N/A' (null population)")
    print("  - Exclude: BUCKET10K = '< 5000' (population < 5,000)")
    print("  - Keep: All LAUs with population >= 5,000")

    original_count = len(df)
    na_count = (df['BUCKET10K'] == 'N/A').sum()
    small_count = (df['BUCKET10K'] == '< 5000').sum()

    filtered_df = df[(df['BUCKET10K'] != 'N/A') & (df['BUCKET10K'] != '< 5000')].copy()
    filtered_count = len(filtered_df)

    print(f"\nFiltering results:")
    print(f"  Original rows: {original_count:,}")
    print(f"  Removed (N/A): {na_count:,}")
    print(f"  Removed (< 5000): {small_count:,}")
    print(f"  ─────────────────────")
    print(f"  Remaining rows: {filtered_count:,}")
    print(f"  Retention rate: {filtered_count/original_count*100:.1f}%")

    # Save to JSON
    output_file = 'data/laus.json'
    print(f"\nExporting to JSON...")
    print(f"  File: {output_file}")
    print(f"  Format: JSON array with records")
    print(f"  Indent: 2 spaces")

    filtered_df.to_json(output_file, orient='records', indent=2)

    import os
    file_size = os.path.getsize(output_file)
    file_size_mb = file_size / (1024 * 1024)

    print(f"\n✓ Export complete!")
    print(f"  File size: {file_size_mb:.1f} MB ({file_size:,} bytes)")
    print(f"  Records: {filtered_count:,}")
    print(f"  Columns: {len(filtered_df.columns)}")

    print("\n" + "="*70)
    print("ALL PROCESSING COMPLETE")
    print("="*70)
