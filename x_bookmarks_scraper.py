"""
X (Twitter) Bookmarks Scraper
-----------------------------
Automates extraction of bookmarked posts from https://x.com using Selenium.
Saves post URL, text, and timestamp into a JSON file in the 'data/' directory.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import os

# ----------------------------
# 1. Setup Chrome with profile
# ----------------------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

# IMPORTANT:
# Replace the below paths with your own only for local use.
# Do NOT hardcode personal directories in public repositories.
profile_dir = os.getenv("SELENIUM_PROFILE_PATH", r"C:\Path\To\ChromeProfile")
profile_name = os.getenv("SELENIUM_PROFILE_NAME", "Profile_1")

options.add_argument(f"user-data-dir={profile_dir}")
options.add_argument(f"profile-directory={profile_name}")

# Keeps browser open after script (optional)
options.add_experimental_option("detach", True)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ----------------------------
# 2. Open bookmarks page
# ----------------------------
driver.get("https://x.com/i/bookmarks")
time.sleep(5)

# ----------------------------
# 3. Scroll & scrape posts
# ----------------------------
bookmarks = []
scroll_round = 0
last_height = driver.execute_script("return document.body.scrollHeight")

while True:
    articles = driver.find_elements(By.XPATH, "//article")
    for article in articles:
        try:
            # Post URL
            link_elem = article.find_element(By.XPATH, ".//a[contains(@href, '/status/')]")
            url = link_elem.get_attribute("href")

            # Full text
            try:
                text_elem = article.find_element(By.XPATH, ".//div[@data-testid='tweetText']")
                full_text = text_elem.text.strip()
            except NoSuchElementException:
                full_text = ""

            # Timestamp
            try:
                time_elem = article.find_element(By.TAG_NAME, "time")
                timestamp = time_elem.get_attribute("datetime")
            except NoSuchElementException:
                timestamp = ""

            post = {"url": url, "text": full_text, "timestamp": timestamp}

            if post not in bookmarks:
                bookmarks.append(post)

        except Exception:
            continue

    # Scroll down
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)
    scroll_round += 1

    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height or scroll_round > 50:
        break
    last_height = new_height

# ----------------------------
# 4. Save to JSON (in /data folder)
# ----------------------------
output_dir = os.path.join(os.getcwd(), "data")
os.makedirs(output_dir, exist_ok=True)  # create folder if missing

output_file = os.path.join(output_dir, "bookmarks_output.json")

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(bookmarks, f, ensure_ascii=False, indent=4)

print(f"Saved {len(bookmarks)} posts to {output_file}")

driver.quit()
