import pandas as pd

df = pd.read_csv("amazon_products_final.csv")

total = len(df)
unique = df["Name"].nunique()

print("Total records:", total)
print("Unique records:", unique)

if total == unique:
    print("✅ No duplicates found")
else:
    print("⚠️ Duplicates exist:", total - unique)

# show few duplicates if any
duplicates = df[df.duplicated(subset=["Name"], keep=False)]

if not duplicates.empty:
    print("\nSample duplicates:")
    print(duplicates.head())