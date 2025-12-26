import pandas as pd
import numpy as np

# 1. Load Data
wheat_raw = pd.read_csv("wheat_raw_data.csv")
weather_data = pd.read_csv("cleaned_weather_database.csv")
cpi_data = pd.read_csv("CPI.csv")
diesel_data = pd.read_csv("dieseal.csv")
petrol_data = pd.read_csv("Petrol.csv")
msp_data = pd.read_csv("wheat & rice MSP.csv")

# 2. Clean Wheat Data
wheat_raw['Arrival_Date'] = pd.to_datetime(wheat_raw['Arrival_Date'], dayfirst=True)
wheat_raw['Year'] = wheat_raw['Arrival_Date'].dt.year
wheat_raw['Month'] = wheat_raw['Arrival_Date'].dt.month

# Construct join key for weather
# Format: "Market, District, State, India"
wheat_raw['Market_Key'] = (
    wheat_raw['Market'].str.strip() + ", " + 
    wheat_raw['District'].str.strip() + ", " + 
    wheat_raw['State'].str.strip() + ", India"
)

# 3. Clean Weather Data
weather_data['Date'] = pd.to_datetime(weather_data['Date'])
# Ensure Market Name is stripped
weather_data['Market Name'] = weather_data['Market Name'].str.strip()

# 4. Clean CPI Data
cpi_data['Year'] = cpi_data['Year'].ffill().astype(int)
month_map = {
    'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
}
cpi_data['Month_Num'] = cpi_data['Month'].map(month_map)
# Handle cases where mapping fails (e.g. typos or different formats), though snippets look clean.

# 5. Clean Diesel Data
# Melt columns like "2023 (₹)", "2024 (₹)"
diesel_melted = diesel_data.melt(id_vars=['Month'], var_name='Year_Str', value_name='Diesel_Price')
diesel_melted['Year'] = diesel_melted['Year_Str'].str.extract(r'(\d+)').astype(int)
diesel_melted['Month_Num'] = diesel_melted['Month'].map(month_map)
diesel_clean = diesel_melted[['Year', 'Month_Num', 'Diesel_Price']].dropna()

# 6. Clean Petrol Data
petrol_melted = petrol_data.melt(id_vars=['Month'], var_name='Year_Str', value_name='Petrol_Price')
petrol_melted['Year'] = petrol_melted['Year_Str'].str.extract(r'(\d+)').astype(int)
petrol_melted['Month_Num'] = petrol_melted['Month'].map(month_map)
petrol_clean = petrol_melted[['Year', 'Month_Num', 'Petrol_Price']].dropna()

# 7. Clean MSP Data
msp_data['Year'] = msp_data['Year'].ffill().astype(int)
msp_data['Month_Num'] = msp_data['Month'].map(month_map)
# Clean price columns (remove commas)
# Columns: "Wheat MSP", "Rice (Paddy) MSP"
for col in ['Wheat MSP', 'Rice (Paddy) MSP']:
    if msp_data[col].dtype == object:
        msp_data[col] = msp_data[col].str.replace(',', '').astype(float)

msp_clean = msp_data[['Year', 'Month_Num', 'Wheat MSP', 'Rice (Paddy) MSP']].dropna()

# 8. Perform Joins

# Join 1: Wheat + Weather
# Left join on wheat (keep all wheat records, add weather if available)
merged_1 = pd.merge(
    wheat_raw, 
    weather_data, 
    left_on=['Arrival_Date', 'Market_Key'], 
    right_on=['Date', 'Market Name'], 
    how='left'
)

# Join 2: + CPI
# CPI Join keys: Year, Month
merged_2 = pd.merge(
    merged_1,
    cpi_data[['Year', 'Month_Num', 'CPI Vegetables', 'CPI Cereals', 'CPI Fuel & Light']],
    left_on=['Year', 'Month'],
    right_on=['Year', 'Month_Num'],
    how='left'
).drop(columns=['Month_Num']) # Drop redundant join key

# Join 3: + Diesel
merged_3 = pd.merge(
    merged_2,
    diesel_clean,
    left_on=['Year', 'Month'],
    right_on=['Year', 'Month_Num'],
    how='left'
).drop(columns=['Month_Num'])

# Join 4: + Petrol
merged_4 = pd.merge(
    merged_3,
    petrol_clean,
    left_on=['Year', 'Month'],
    right_on=['Year', 'Month_Num'],
    how='left'
).drop(columns=['Month_Num'])

# Join 5: + MSP
final_merged = pd.merge(
    merged_4,
    msp_clean,
    left_on=['Year', 'Month'],
    right_on=['Year', 'Month_Num'],
    how='left'
).drop(columns=['Month_Num'])

# Check results
print("Final Shape:", final_merged.shape)
print("Columns:", final_merged.columns.tolist())
print(final_merged.head())
print(final_merged.isnull().sum()) # Check match quality

# Output file
final_merged.to_csv("wheat_dataset_final.csv", index=False)