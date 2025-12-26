import pandas as pd

# Load the combined database
df = pd.read_csv("final_combined_weather_database.csv")

print("Original columns:", df.columns.tolist())


# Function to coalesce columns
def consolidate_columns(df, base_name):
    # Potential variations
    variations = [base_name, f"{base_name}_x", f"{base_name}_y"]

    # Identify which of these exist in the dataframe
    existing_vars = [v for v in variations if v in df.columns]

    if not existing_vars:
        return df

    print(f"Consolidating {base_name}: found {existing_vars}")

    # Start with the first available column as the base
    # If the exact 'base_name' column doesn't exist, we create it from the first variation
    if base_name not in df.columns:
        df[base_name] = df[existing_vars[0]]

    # Fill NaNs in the base column with values from the other variations
    for col in existing_vars:
        if col != base_name:
            df[base_name] = df[base_name].fillna(df[col])

    # Drop the suffix columns (keep only the base_name)
    cols_to_drop = [v for v in existing_vars if v != base_name]
    if cols_to_drop:
        df.drop(columns=cols_to_drop, inplace=True)

    return df


# List of base variables that seem to be duplicated based on previous output
# We can also detect them dynamically
cols_to_fix = [
    "temperature_2m_max",
    "temperature_2m_mean",
    "temperature_2m_min",
    # Add others if potentially duplicated, though previous output suggested mainly these
    "relative_humidity_2m_max",
    "relative_humidity_2m_min",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "precipitation_hours",
    "wind_speed_10m_max",
    "surface_pressure_min",
    "surface_pressure_max",
    "surface_pressure_mean",
    "soil_moisture_7_to_28cm_min",
    "soil_moisture_7_to_28cm_max",
    "soil_moisture_7_to_28cm_mean",
    "soil_moisture_28_to_100cm_min",
    "soil_moisture_28_to_100cm_max",
    "soil_moisture_28_to_100cm_mean",
]

for col in cols_to_fix:
    df = consolidate_columns(df, col)

# Final check for any remaining suffix columns just in case
remaining_suffix_cols = [c for c in df.columns if c.endswith("_x") or c.endswith("_y")]
if remaining_suffix_cols:
    print("Warning: Remaining suffix columns found:", remaining_suffix_cols)

print("\nFinal columns:", df.columns.tolist())
print(f"Final shape: {df.shape}")

# Save the cleaned database
df.to_csv("cleaned_weather_database.csv", index=False)
