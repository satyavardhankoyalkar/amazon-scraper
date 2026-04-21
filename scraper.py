from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
import random
import re


# ===== USER INPUT =====
keywords_input = input("Enter products (comma separated): ")
keywords = [k.strip() for k in keywords_input.split(",")]

target_count = int(input("Enter number of records you want: "))

# ===== DRIVER SETUP =====
service = Service("chromedriver.exe")
driver = webdriver.Chrome(service=service)
wait = WebDriverWait(driver, 10)

# ===== DATA STORAGE =====
all_data = []
seen_names = set()

# ===== SCRAPING =====
for keyword in keywords:
    print(f"\n🔍 Searching for: {keyword}")

    for page in range(1, 50):
        if len(all_data) >= target_count:
            break

        url = f"https://www.amazon.in/s?k={keyword}&page={page}"
        print(f"Page {page} | Collected: {len(all_data)}")

        driver.get(url)

        # wait for page load
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(2 + random.random())

        try:
            products = wait.until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "div.s-main-slot div.s-result-item")
                )
            )
        except:
            print("⚠️ No products found, moving to next keyword...")
            break

        for product in products:
            if len(all_data) >= target_count:
                break

            try:
                name = product.find_element(By.CSS_SELECTOR, "h2 span").text
                price = product.find_element(By.CSS_SELECTOR, ".a-price-whole").text

                # ===== CLEAN + UNIQUE CHECK =====
                clean_name = re.sub(r'\s+', ' ', name).strip().lower()

                if clean_name not in seen_names:
                    seen_names.add(clean_name)

                    print(name, "-", price)

                    all_data.append({
                        "Name": name,
                        "Price": price,
                        "Keyword": keyword,
                        "Page": page
                    })

            except:
                continue

    if len(all_data) >= target_count:
        break

# ===== SAVE DATA =====
df = pd.DataFrame(all_data)

# final dedup safety
df["Name"] = df["Name"].str.strip().str.lower()
df = df.drop_duplicates(subset=["Name"])

df.to_csv("amazon_products_final.csv", index=False)

print("\n==============================")
print(f"Keywords: {keywords}")
print(f"Requested: {target_count}")
print(f"Collected (unique): {len(df)} ✅")
print("Saved to amazon_products_final.csv")
print("==============================")

driver.quit()