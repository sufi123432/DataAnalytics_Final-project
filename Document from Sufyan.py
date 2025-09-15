
import pandas as pd
import numpy as np
from pathlib import Path
import datetime

p = Path(__file__).parent
raw = p / "hr_raw.xlsx"
df = pd.read_excel(raw)

# --- Cleaning & type fixes
df['HireDate'] = pd.to_datetime(df['HireDate']).dt.date
df['TerminationDate'] = pd.to_datetime(df['TerminationDate']).dt.date
df['Attrition'] = df['Attrition'].fillna('No')

# Feature: Tenure in months
today = datetime.date.today()
def tenure_months(row):
    end = row['TerminationDate'] if pd.notna(row['TerminationDate']) else today
    return int((end - row['HireDate']).days / 30)

df['TenureMonths'] = df.apply(tenure_months, axis=1)

# Binary flag for Attrition
df['AttritionFlag'] = df['Attrition'].apply(lambda x: 1 if str(x).strip().lower()=='yes' else 0)

# Annual income
df['AnnualIncome'] = df['MonthlyIncome'] * 12

# Basic aggregations
agg_dept = df.groupby('Department').agg(
    EmployeeCount=('EmployeeID','count'),
    AvgMonthlyIncome=('MonthlyIncome','mean'),
    AttritionRate=('AttritionFlag','mean'),
    AvgTenureMonths=('TenureMonths','mean'),
    AvgPerformance=('PerformanceRating','mean')
).reset_index()
agg_dept['AttritionRate'] = agg_dept['AttritionRate'].round(3)

agg_role = df.groupby('JobRole').agg(
    EmployeeCount=('EmployeeID','count'),
    AvgMonthlyIncome=('MonthlyIncome','mean'),
    AttritionRate=('AttritionFlag','mean'),
    AvgTenureMonths=('TenureMonths','mean'),
    AvgPerformance=('PerformanceRating','mean')
).reset_index()
agg_role['AttritionRate'] = agg_role['AttritionRate'].round(3)

# Save processed files
processed_xlsx = p / "hr_processed.xlsx"
processed_csv = p / "hr_processed.csv"
df.to_excel(processed_xlsx, index=False)
df.to_csv(processed_csv, index=False)
agg_dept.to_csv(p / "agg_by_dept.csv", index=False)
agg_role.to_csv(p / "agg_by_role.csv", index=False)

print("Processed files saved:")
print(" -", processed_xlsx)
print(" -", processed_csv)
print(" -", p / "agg_by_dept.csv")
print(" -", p / "agg_by_role.csv")
