import pandas as pd
from pathlib import Path
from data_validation import validate_required_columns

# ==========================================================
# FINOPSFLOW - CLOUD COST INTELLIGENCE ENGINE
# COMPLETE EDA AND DATA INVESTIGATION
# STEP 1 TO STEP 31
# ==========================================================

# STEP 1: DATASET PATH

file_path = Path("data/raw/focus_sample_10000.csv")
output_folder = Path("data/processed")

output_folder.mkdir(parents=True, exist_ok=True)

# STEP 2: LOAD DATASET

print("\n========== LOADING DATASET ==========")

if not file_path.exists():
    raise FileNotFoundError(f"Dataset not found: {file_path}")

df = pd.read_csv(file_path)

# Stop immediately if the CSV contains no records.
if df.empty:
    raise ValueError("Dataset is empty.")

# These columns are required by the current 31-step analysis below.
# If one is missing, validation reports it before the analysis fails later.
required_columns = [
    "ProviderName",
    "BillingCurrency",
    "ServiceName",
    "ServiceCategory",
    "ChargeCategory",
    "BilledCost",
    "EffectiveCost",
    "ListCost",
    "ContractedCost",
    "PricingQuantity",
    "ConsumedQuantity",
    "ChargeDescription",
    "ResourceId",
    "ResourceName",
    "ResourceType",
    "AvailabilityZone",
    "CommitmentDiscountName",
    "CommitmentDiscountCategory",
    "CommitmentDiscountId",
    "CommitmentDiscountStatus",
    "CommitmentDiscountType",
    "PricingUnit",
    "ConsumedUnit",
    "SkuId",
    "Id",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "Tags",
]

# Check that every column used by this version of the analysis exists.
validate_required_columns(df, required_columns)

print("Dataset loaded successfully!")


# Safely convert important numeric columns
numeric_columns = [
    "BilledCost",
    "EffectiveCost",
    "ListCost",
    "ContractedCost",
    "PricingQuantity",
    "ConsumedQuantity"
]

for column in numeric_columns:
    if column in df.columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )


# STEP 3: FIRST FIVE RECORDS

print("\n========== FIRST 5 RECORDS ==========")
print(df.head().to_string())


# STEP 4: DATASET DIMENSIONS

print("\n========== DATASET SIZE ==========")

print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])


# STEP 5: COLUMN NAMES

print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())


# STEP 6: DATA TYPES

print("\n========== DATA TYPES ==========")
print(df.dtypes.to_string())


# STEP 7: MISSING VALUES

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum().to_string())


# STEP 8: DUPLICATE RECORDS

print("\n========== DUPLICATE RECORDS ==========")

print("Total Duplicates:", df.duplicated().sum())


# STEP 9: MISSING VALUE ANALYSIS

print("\n========== MISSING VALUE ANALYSIS ==========")

missing_count = df.isnull().sum()

missing_percentage = (
    missing_count / len(df)
) * 100

missing_report = pd.DataFrame({
    "Missing_Count": missing_count,
    "Missing_Percentage": missing_percentage
})

missing_report = missing_report.sort_values(
    by="Missing_Percentage",
    ascending=False
)

print(missing_report.to_string())


# STEP 10: CLOUD PROVIDERS

print("\n========== CLOUD PROVIDERS ==========")

print(
    df["ProviderName"]
    .value_counts(dropna=False)
)


# STEP 11: BILLING CURRENCIES

print("\n========== BILLING CURRENCIES ==========")

print(
    df["BillingCurrency"]
    .value_counts(dropna=False)
)


# STEP 12: TOP 10 CLOUD SERVICES

print("\n========== TOP 10 CLOUD SERVICES ==========")

print(
    df["ServiceName"]
    .value_counts()
    .head(10)
)


# STEP 13: SERVICE CATEGORIES

print("\n========== SERVICE CATEGORIES ==========")

print(
    df["ServiceCategory"]
    .value_counts(dropna=False)
)


# STEP 14: CHARGE CATEGORIES

print("\n========== CHARGE CATEGORIES ==========")

print(
    df["ChargeCategory"]
    .value_counts(dropna=False)
)


# STEP 15: TOTAL CLOUD SPENDING

print("\n========== TOTAL CLOUD SPENDING ==========")

total_spending = df["BilledCost"].sum()

print(
    "Total Cloud Spending:",
    round(total_spending, 2),
    "USD"
)


# STEP 16: SPENDING BY CLOUD PROVIDER

print("\n========== SPENDING BY CLOUD PROVIDER ==========")

provider_spending = (
    df.groupby("ProviderName", dropna=False)["BilledCost"]
    .sum()
    .sort_values(ascending=False)
)

print(provider_spending.round(2))


# STEP 17: TOP 10 SERVICES BY SPENDING

print("\n========== TOP 10 SERVICES BY SPENDING ==========")

service_spending = (
    df.groupby("ServiceName", dropna=False)["BilledCost"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print(service_spending.round(2))


# STEP 18: SPENDING BY SERVICE CATEGORY

print("\n========== SPENDING BY SERVICE CATEGORY ==========")

category_spending = (
    df.groupby("ServiceCategory", dropna=False)["BilledCost"]
    .sum()
    .sort_values(ascending=False)
)

print(category_spending.round(2))


# STEP 19: CATEGORY SPENDING PERCENTAGE

print("\n========== CATEGORY SPENDING PERCENTAGE ==========")

if total_spending != 0:

    category_percentage = (
        category_spending / total_spending
    ) * 100

else:
    category_percentage = category_spending * 0

print(category_percentage.round(2))


# STEP 20: NEGATIVE BILLING RECORDS

print("\n========== NEGATIVE BILLING RECORDS ==========")

negative_records = df[
    df["BilledCost"] < 0
].copy()

print("Total Negative Records:", len(negative_records))

print("\nNegative Records Details:")

negative_columns = [
    "ProviderName",
    "ServiceName",
    "ServiceCategory",
    "ChargeCategory",
    "ChargeDescription",
    "BilledCost"
]

print(
    negative_records[negative_columns]
    .to_string(index=False)
)


# STEP 21: SPENDING BY CHARGE CATEGORY

print("\n========== SPENDING BY CHARGE CATEGORY ==========")

charge_spending = (
    df.groupby("ChargeCategory", dropna=False)["BilledCost"]
    .agg(["count", "sum"])
    .sort_values(by="sum", ascending=False)
)

print(charge_spending.round(2))


# STEP 22: WEB CATEGORY INVESTIGATION

print("\n========== WEB CATEGORY INVESTIGATION ==========")

web_records = df[
    df["ServiceCategory"] == "Web"
].copy()

print("Total Web Records:", len(web_records))

print("\nWeb Spending Summary:")

print(
    web_records["BilledCost"]
    .agg(["count", "sum", "min", "max"])
    .round(2)
)

print("\nWeb Records Details:")

web_columns = [
    "ProviderName",
    "ServiceName",
    "ChargeCategory",
    "ChargeDescription",
    "BilledCost"
]

print(
    web_records[web_columns]
    .to_string(index=False)
)


# ADDITIONAL NEGATIVE BILLING INVESTIGATION

print("\n========== NEGATIVE RECORDS BY CHARGE CATEGORY ==========")

negative_summary = (
    negative_records
    .groupby("ChargeCategory", dropna=False)
    .agg(
        Negative_Record_Count=("BilledCost", "count"),
        Total_Negative_Amount=("BilledCost", "sum")
    )
)

print(negative_summary.round(4))


print("\n========== NEGATIVE RECORDS BY PROVIDER ==========")

provider_negative = (
    negative_records
    .groupby("ProviderName", dropna=False)
    .agg(
        Negative_Record_Count=("BilledCost", "count"),
        Total_Negative_Amount=("BilledCost", "sum")
    )
)

print(provider_negative.round(4))


print("\n========== NEGATIVE RECORDS BY SERVICE CATEGORY ==========")

service_negative = (
    negative_records
    .groupby("ServiceCategory", dropna=False)
    .agg(
        Negative_Record_Count=("BilledCost", "count"),
        Total_Negative_Amount=("BilledCost", "sum")
    )
    .sort_values("Total_Negative_Amount")
)

print(service_negative.round(4))


print("\n========== LARGEST 15 NEGATIVE BILLING RECORDS ==========")

print(
    negative_records
    .nsmallest(15, "BilledCost")[negative_columns]
    .to_string(index=False)
)


# STEP 23: NEGATIVE MICROSOFT USAGE INVESTIGATION

print("\n========== NEGATIVE MICROSOFT USAGE RECORDS ==========")

negative_usage = negative_records[
    (negative_records["ProviderName"] == "Microsoft") &
    (negative_records["ChargeCategory"] == "Usage")
].copy()

print(
    "Total Negative Microsoft Usage Records:",
    len(negative_usage)
)


print("\n========== MICROSOFT NEGATIVE USAGE BY SERVICE ==========")

microsoft_service_summary = (
    negative_usage
    .groupby("ServiceName", dropna=False)
    .agg(
        Record_Count=("BilledCost", "count"),
        Total_Negative_Cost=("BilledCost", "sum")
    )
    .sort_values("Total_Negative_Cost")
)

print(microsoft_service_summary.round(4))


print("\n========== NEGATIVE QUANTITY CHECK ==========")

for column in [
    "PricingQuantity",
    "ConsumedQuantity",
    "ListCost",
    "EffectiveCost"
]:

    print(
        f"Negative {column}:",
        (negative_usage[column] < 0).sum()
    )


print("\n========== TOP 15 MICROSOFT NEGATIVE USAGE RECORDS ==========")

columns_to_show = [
    "ServiceName",
    "ChargeDescription",
    "BilledCost",
    "EffectiveCost",
    "ListCost",
    "ContractedCost",
    "PricingQuantity",
    "ConsumedQuantity",
    "PricingUnit",
    "ConsumedUnit"
]

print(
    negative_usage
    .nsmallest(15, "BilledCost")[columns_to_show]
    .to_string(index=False)
)


# STEP 24: POSITIVE AND NEGATIVE USAGE COMPARISON

print("\n========== POSITIVE AND NEGATIVE USAGE COMPARISON ==========")

match_columns = [
    "ProviderName",
    "ServiceName",
    "ResourceId",
    "SkuId",
    "ChargeDescription",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

microsoft_usage = df[
    (df["ProviderName"] == "Microsoft") &
    (df["ChargeCategory"] == "Usage")
].copy()

# Convert dates in the comparison copy
for column in ["ChargePeriodStart", "ChargePeriodEnd"]:
    microsoft_usage[column] = pd.to_datetime(
        microsoft_usage[column],
        errors="coerce"
    )

usage_comparison = (
    microsoft_usage
    .groupby(match_columns, dropna=False)
    .agg(
        Record_Count=("BilledCost", "count"),
        Positive_Records=("BilledCost", lambda x: (x > 0).sum()),
        Negative_Records=("BilledCost", lambda x: (x < 0).sum()),
        Net_Billed_Cost=("BilledCost", "sum"),
        Net_Consumed_Quantity=("ConsumedQuantity", "sum")
    )
    .reset_index()
)

possible_reversals = usage_comparison[
    (usage_comparison["Positive_Records"] > 0) &
    (usage_comparison["Negative_Records"] > 0)
]

print(
    "Groups with Both Positive and Negative Records:",
    len(possible_reversals)
)

print("\nPossible Matching Records:")

print(
    possible_reversals[
        [
            "ServiceName",
            "ChargeDescription",
            "Record_Count",
            "Positive_Records",
            "Negative_Records",
            "Net_Billed_Cost",
            "Net_Consumed_Quantity"
        ]
    ].head(30).to_string(index=False)
)


# STEP 25: REVERSAL TRANSACTION DETAILS

print("\n========== POSSIBLE REVERSAL TRANSACTION DETAILS ==========")

reversal_keys = possible_reversals[
    match_columns
].drop_duplicates()

reversal_details = microsoft_usage.merge(
    reversal_keys,
    on=match_columns,
    how="inner"
)

detail_columns = [
    "Id",
    "ServiceName",
    "ResourceId",
    "SkuId",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "ConsumedQuantity",
    "PricingQuantity",
    "BilledCost",
    "EffectiveCost"
]

reversal_details = reversal_details.sort_values(
    by=["ServiceName", "ChargeDescription", "BilledCost"]
)

print(
    reversal_details[detail_columns]
    .to_string(index=False)
)

print(
    "\nTotal Records Inspected:",
    len(reversal_details)
)


# STEP 26: DATA QUALITY REPORT

print("\n========== STEP 26: DATA QUALITY REPORT ==========")

total_rows = len(df)

data_quality = pd.DataFrame({
    "Column_Name": df.columns,
    "Data_Type": df.dtypes.astype(str).values,
    "Missing_Count": df.isnull().sum().values,
    "Missing_Percentage": (
        df.isnull().sum().values / total_rows
    ) * 100,
    "Unique_Values": df.nunique(dropna=True).values
})


def classify_missing(percentage):

    if percentage == 0:
        return "Complete"

    elif percentage < 5:
        return "Low Missingness"

    elif percentage < 30:
        return "Moderate Missingness"

    elif percentage < 80:
        return "High Missingness"

    else:
        return "Very High Missingness"


data_quality["Missing_Category"] = (
    data_quality["Missing_Percentage"]
    .apply(classify_missing)
)


def recommend_action(row):

    if row["Missing_Percentage"] == 0:
        return "Retain - Complete"

    elif row["Missing_Percentage"] >= 80:
        return "Investigate - Mostly Missing"

    elif row["Column_Name"] == "Tags":
        return "Investigate - Optional Metadata"

    else:
        return "Retain - Check Missing Values"


data_quality["Recommended_Action"] = data_quality.apply(
    recommend_action,
    axis=1
)

data_quality = data_quality.sort_values(
    by="Missing_Percentage",
    ascending=False
)

print("\nTotal Rows:", total_rows)
print("Total Columns:", len(df.columns))

print("\n========== COMPLETE DATA QUALITY REPORT ==========")

print(data_quality.to_string(index=False))


print("\n========== MISSING DATA CATEGORY SUMMARY ==========")

print(
    data_quality["Missing_Category"]
    .value_counts()
    .to_string()
)

data_quality.to_csv(
    output_folder / "data_quality_report.csv",
    index=False
)

print("\nData Quality Report Saved Successfully!")


# STEP 27: MISSING VALUE PATTERNS

print("\n========== STEP 27: MISSING VALUE INVESTIGATION ==========")

resource_columns = [
    "ResourceId",
    "ResourceName",
    "ResourceType",
    "AvailabilityZone"
]

print("\n========== RESOURCE INFORMATION BY PROVIDER ==========")

resource_missing = (
    df.groupby("ProviderName")[resource_columns]
    .agg(lambda column: column.isnull().sum())
)

print(resource_missing.to_string())


print("\n========== TAGS MISSING BY PROVIDER ==========")

tags_analysis = (
    df.groupby("ProviderName")
    .agg(
        Total_Records=("Tags", "size"),
        Missing_Tags=("Tags", lambda x: x.isnull().sum()),
        Available_Tags=("Tags", lambda x: x.notnull().sum())
    )
)

tags_analysis["Missing_Percentage"] = (
    tags_analysis["Missing_Tags"] /
    tags_analysis["Total_Records"]
) * 100

print(tags_analysis.to_string())


commitment_columns = [
    "CommitmentDiscountName",
    "CommitmentDiscountCategory",
    "CommitmentDiscountId",
    "CommitmentDiscountStatus",
    "CommitmentDiscountType"
]

print("\n========== COMMITMENT INFORMATION BY CHARGE CATEGORY ==========")

for column in commitment_columns:

    print(f"\nColumn: {column}")

    commitment_analysis = (
        df.groupby("ChargeCategory", dropna=False)
        .agg(
            Total_Records=(column, "size"),
            Missing_Records=(column, lambda x: x.isnull().sum()),
            Available_Records=(column, lambda x: x.notnull().sum())
        )
    )

    commitment_analysis["Missing_Percentage"] = (
        commitment_analysis["Missing_Records"] /
        commitment_analysis["Total_Records"]
    ) * 100

    print(commitment_analysis.to_string())

print("\n========== STEP 27 COMPLETED ==========")


# STEP 28: COMMITMENT DISCOUNT VALIDATION

print("\n========== STEP 28: VALIDATION ==========")

print("\n========== CHARGE CATEGORY COUNTS ==========")

print(
    df["ChargeCategory"]
    .value_counts(dropna=False)
    .to_string()
)

commitment_records = df[
    df[commitment_columns].notna().any(axis=1)
].copy()

print("\n========== RECORDS WITH COMMITMENT INFORMATION ==========")

print("Total records:", len(commitment_records))

print("\nRecords by Charge Category:")

print(
    commitment_records["ChargeCategory"]
    .value_counts(dropna=False)
    .to_string()
)


print("\n========== COMMITMENT RECORD DETAILS ==========")

display_columns = [
    "ProviderName",
    "ServiceName",
    "ChargeCategory",
    "CommitmentDiscountName",
    "CommitmentDiscountCategory",
    "CommitmentDiscountId",
    "CommitmentDiscountStatus",
    "CommitmentDiscountType",
    "BilledCost"
]

print(
    commitment_records[display_columns]
    .to_string(index=False)
)


print("\n========== INDIVIDUAL COMMITMENT COLUMN COUNTS ==========")

for column in commitment_columns:

    print(
        column,
        "| Available:", df[column].notna().sum(),
        "| Missing:", df[column].isna().sum()
    )

print("\n========== STEP 28 COMPLETED ==========")


# STEP 29: DATA TYPE INVESTIGATION

print("\n========== STEP 29: DATA TYPE INVESTIGATION ==========")

print("\n========== COLUMN DATA TYPES ==========")

print(df.dtypes.to_string())


print("\n========== NUMERIC COLUMNS ==========")

print(
    df.select_dtypes(include="number")
    .columns.tolist()
)


print("\n========== TEXT COLUMNS ==========")

print(
    df.select_dtypes(include=["object", "string"])
    .columns.tolist()
)


date_columns = [
    column for column in df.columns
    if "date" in column.lower()
    or "periodstart" in column.lower()
    or "periodend" in column.lower()
]

print("\n========== DATE-RELATED COLUMNS ==========")

for column in date_columns:

    print("\nColumn:", column)
    print("Current data type:", df[column].dtype)

    print(
        "Sample values:",
        df[column].dropna().head(3).tolist()
    )

print("\n========== STEP 29 COMPLETED ==========")


# STEP 30: DATE CONVERSION AND VALIDATION

print("\n========== STEP 30: DATE VALIDATION ==========")

date_columns = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

# Create a separate copy
date_df = df[date_columns].copy()

# Convert all date columns
for column in date_columns:

    date_df[column] = pd.to_datetime(
        date_df[column],
        errors="coerce",
        utc=True
    )


print("\n========== CONVERTED DATE TYPES ==========")

print(date_df.dtypes.to_string())


print("\n========== INVALID DATE COUNTS ==========")

for column in date_columns:

    invalid_count = date_df[column].isna().sum()

    print(column, ":", invalid_count)


print("\n========== DATE RANGES ==========")

for column in date_columns:

    print("\nColumn:", column)
    print("Earliest:", date_df[column].min())
    print("Latest:", date_df[column].max())


# Calculate charge duration
date_df["Charge_Duration_Hours"] = (
    date_df["ChargePeriodEnd"] -
    date_df["ChargePeriodStart"]
).dt.total_seconds() / 3600


print("\n========== CHARGE DURATION ANALYSIS ==========")

print(
    date_df["Charge_Duration_Hours"]
    .describe()
    .to_string()
)


print(
    "\nNegative Durations:",
    (date_df["Charge_Duration_Hours"] < 0).sum()
)

print(
    "Zero Durations:",
    (date_df["Charge_Duration_Hours"] == 0).sum()
)


print("\n========== BILLING PERIOD COMBINATIONS ==========")

print(
    date_df[
        ["BillingPeriodStart", "BillingPeriodEnd"]
    ]
    .value_counts()
    .to_string()
)

print("\n========== STEP 30 COMPLETED ==========")


# STEP 31: CHARGE DURATION OUTLIER INVESTIGATION

print("\n========== STEP 31: CHARGE DURATION OUTLIER INVESTIGATION ==========")

# Use converted dates from date_df
df["ChargeDurationHours"] = (
    date_df["Charge_Duration_Hours"]
)

print("\n========== DURATION STATISTICS ==========")

print(
    df["ChargeDurationHours"]
    .describe()
    .to_string()
)


# Records exceeding 24 hours
long_duration = df[
    df["ChargeDurationHours"] > 24
].copy()

print("\n========== RECORDS ABOVE 24 HOURS ==========")

print("Total records:", len(long_duration))


print("\n========== TOP 10 LONGEST CHARGES ==========")

columns_to_display = [
    "ProviderName",
    "ServiceName",
    "ChargeCategory",
    "ChargeDescription",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "ChargeDurationHours",
    "BilledCost"
]

# Display converted dates
long_duration["ChargePeriodStart"] = (
    date_df.loc[long_duration.index, "ChargePeriodStart"]
)

long_duration["ChargePeriodEnd"] = (
    date_df.loc[long_duration.index, "ChargePeriodEnd"]
)

print(
    long_duration
    .sort_values(
        by="ChargeDurationHours",
        ascending=False
    )[columns_to_display]
    .head(10)
    .to_string(index=False)
)


print("\n========== LONG DURATION BY PROVIDER ==========")

print(
    long_duration
    .groupby("ProviderName", dropna=False)
    .agg(
        Record_Count=("Id", "count"),
        Average_Duration=("ChargeDurationHours", "mean"),
        Maximum_Duration=("ChargeDurationHours", "max")
    )
    .round(2)
    .to_string()
)


print("\n========== STEP 31 COMPLETED ==========")


# ==========================================================
# SAVE ANALYSIS OUTPUT
# ==========================================================

print("\n========== FINOPSFLOW EDA COMPLETED ==========")

# Save dataset with additional analysis column
analysis_output = output_folder / "eda_analyzed_dataset.csv"

df.to_csv(
    analysis_output,
    index=False
)

# Save duration investigation
duration_output = output_folder / "charge_duration_analysis.csv"

long_duration.to_csv(
    duration_output,
    index=False
)

print("\nOUTPUT FILES SAVED SUCCESSFULLY!")

print("1. Data Quality Report:")
print(output_folder / "data_quality_report.csv")

print("\n2. EDA Analyzed Dataset:")
print(analysis_output)

print("\n3. Charge Duration Analysis:")
print(duration_output)

print("\n========== FINOPSFLOW STEP 1 TO 31 COMPLETED ==========")
