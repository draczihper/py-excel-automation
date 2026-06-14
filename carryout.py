import time
import random
import pandas as pd

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service

from webdriver_manager.chrome import ChromeDriverManager


# ======================================
# CONFIG
# ======================================

URL = "https://tanesw.tra.go.tz/cgme/wrhs/cro/cgme0401008q?menuId=menu_cgme0512"

EXCEL_PATH = r"C:\Users\dracz\repos\py-excel_automation\courier.xlsx"

START_DATE = "01/01/2020"

FIRST_NAMES = [
    # Islamic Men
    "Muhammad", "Ahmed", "Omar", "Ali", "Hassan", "Ibrahim", "Yusuf", "Zaid", 
    "Hamza", "Mustafa", "Bilal", "Idris", "Kareem", 
    # Islamic Women
    "Fatima", "Aisha", "Zainab", "Maryam", "Khadija", "Amira", "Layla", "Hana", 
    "Safiya", "Yasmin", "Nora", "Sarah", "Farah",
    # Christian Men
    "John", "Peter", "Paul", "Matthew", "David", "James", "Mark", "Luke", 
    "Simon", "Andrew", "Thomas", "Stephen",
    # Christian Women
    "Mary", "Elizabeth", "Catherine", "Grace", "Rebecca", "Hannah", "Rachel", 
    "Abigail", "Ruth", "Esther", "Martha", "Sarah"
]


# ======================================
# LOAD EXCEL
# ======================================

df = pd.read_excel(EXCEL_PATH)

cargo_refs = df.iloc[:, 1].dropna().astype(str).tolist()

print(f"Loaded {len(cargo_refs)} records")


# ======================================
# BROWSER
# ======================================

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 5)


# ======================================
# LOGIN
# ======================================

driver.get(URL)

print("\nLOGIN MANUALLY THEN PRESS ENTER...")
input()


# ======================================
# MAIN LOOP
# ======================================

for idx, cargo_ref in enumerate(cargo_refs, start=1):

    try:

        print(f"\n[{idx}/{len(cargo_refs)}] Processing {cargo_ref}")

        # ======================================
        # OPEN SEARCH PAGE
        # ======================================

        driver.get(URL)

        # ======================================
        # DATE FROM
        # ======================================

        from_date = wait.until(
            EC.presence_of_element_located(
                (By.NAME, "srchAprvDtFrom")
            )
        )

        from_date.send_keys(Keys.CONTROL + "a")
        from_date.send_keys(START_DATE)

        # ======================================
        # DATE TO
        # ======================================

        to_date = driver.find_element(
            By.NAME,
            "srchAprvDtTo"
        )

        to_date.send_keys(Keys.CONTROL + "a")
        to_date.send_keys(time.strftime("%d/%m/%Y"))

        # ======================================
        # CARGO REF
        # ======================================

        cargo_input = driver.find_element(
            By.NAME,
            "srchCrn"
        )

        cargo_input.clear()
        cargo_input.send_keys(cargo_ref)

        # ======================================
        # SEARCH
        # ======================================

        search_btn = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(., 'Search')]"
                )
            )
        )

        search_btn.click()

        print("Searching...")

        # ======================================
        # WAIT FOR RESULT LINK
        # ======================================

        time.sleep(1.5)

        ref_xpath = "//*[@id='root']/div[2]/div/main/div/div[3]/div/div[2]/div[1]/div[1]/div[2]/div/div/div[2]/div[3]/div/a"

        wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    ref_xpath
                )
            )
        )

        # VERY IMPORTANT:
        # Re-find the element AFTER rendering completes

        time.sleep(1)

        ref_link = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    ref_xpath
                )
            )
        )

        # Scroll into view first

        driver.execute_script(
            "arguments[0].scrollIntoView(true);",
            ref_link
        )

        time.sleep(1)

        # Use JavaScript click (more stable for React pages)

        driver.execute_script(
            "arguments[0].click();",
            ref_link
        )

        print("Opened search result")

        time.sleep(1.5)
        # ======================================
        # FIND ALL REQUIRED INPUTS
        # ======================================

        driver_name = wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//*[@id='root']/div[2]/div/main/div/div[3]/div/div/div[2]/div[1]/div/div[2]/div[1]/div[1]/div[2]/div/div/div[2]/div[6]/div/div/div/div/div/div/div/div/input"
                )
            )
        )

        licence_no = wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//*[@id='root']/div[2]/div/main/div/div[3]/div/div/div[2]/div[1]/div/div[2]/div[1]/div[1]/div[2]/div/div/div[2]/div[7]/div/div/div/div/div/div/div/div/input"
                )
            )
        )

        vehicle_no = wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//*[@id='root']/div[2]/div/main/div/div[3]/div/div/div[2]/div[1]/div/div[2]/div[1]/div[1]/div[2]/div/div/div[2]/div[8]/div/div/div/div/div/div/div/div/input"
                )
            )
        )


        # ======================================
        # DRIVER NAME
        # ======================================

        driver_name.send_keys(
            random.choice(FIRST_NAMES)
        )

        # ======================================
        # LICENCE NO
        # ======================================

        licence_no.send_keys("NA")

        # ======================================
        # VEHICLE NO
        # ======================================

        vehicle_no.send_keys(
            str(random.randint(10000, 99999))
        )

        # ======================================
        # CHECKBOX
        # ======================================

        checkbox = driver.find_element(
            By.XPATH,
            "//input[@type='checkbox']"
        )

        if not checkbox.is_selected():
            checkbox.click()

        # ======================================
        # SAVE
        # ======================================

        save_btn = driver.find_element(
            By.XPATH,
            "//button[contains(., 'Save')]"
        )

        save_btn.click()

        save_prompt_btn = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(., 'OK')]"
                )
            )
        )

        save_prompt_btn.click()

        save_close_btn = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(., 'Close')]"
                )
            )
        )

        save_close_btn.click()

        time.sleep(1)

        # ======================================
        # SUBMIT
        # ======================================

        submit_btn = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(., 'Submit')]"
                )
            )
        )

        submit_btn.click()

        
        submit_prompt_btn = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(., 'OK')]"
                )
            )
        )

        submit_prompt_btn.click()

        submit_close_btn = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(., 'Close')]"
                )
            )
        )

        submit_close_btn.click()

        print(f"SUCCESS: {cargo_ref}")

        

    except Exception as e:

        """ import traceback

        print(f"\nFAILED: {cargo_ref}")

        print(type(e).__name__)
        print(str(e))

        traceback.print_exc() """

        print("Skipping to next cargo ref...")

        continue


print("\nALL DONE")