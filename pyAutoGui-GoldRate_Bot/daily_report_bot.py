"""
Prerequisite:
        pip install pyautogui   # For GUI automation (mouse/keyboard control)
        pip install pyperclip   # For clipboard operations (copy/paste)
        pip install openpyxl    # For Excel file handling
        pip install pygetwindow # For window management (activate, restore, etc.)
        pip install pillow      # For image processing (screenshot capture)
Install everything in one command:
         pip install pyautogui pyperclip pygetwindow pillow
"""

import os  # For file path handling
import re  # For regex parsing of price and trend
import time  # For sleep/waiting between actions
from datetime import datetime  # For timestamping the report
import pyautogui  # For GUI automation (mouse/keyboard control)
import pyperclip  # For clipboard operations (copy/paste)
import pygetwindow as gw  # For window management (activate, restore, etc.)

# --- Configuration & Safety ---
pyautogui.FAILSAFE = True  # Move mouse to top-left corner to abort immediately
pyautogui.PAUSE = 0.5  # Brief pause after every PyAutoGUI action for stability
today_date = datetime.now().strftime("%Y-%m-%d")

TARGET_URL = "https://goldprice.org/live-gold-price.html"
OUTPUT_DIR = os.path.dirname(
    os.path.abspath(__file__)
)  # Use script's directory for output files


"""Polls active windows until a matching title appears, then activates it."""


def wait_for_window(title_substring, timeout=20):
    start_time = time.time()
    while time.time() - start_time < timeout:  # Poll for the window title substring
        windows = gw.getWindowsWithTitle(
            title_substring
        )  # windows is a list and matches the title substring
        if windows:  # windows is not empty
            win = windows[0]  # Use the first matching window
            win.maximize()
            try:
                if win.isMinimized:
                    win.restore()  # Restore if minimized
                win.activate()
                # Bring the window to the foreground
                time.sleep(2)
                return win
            except Exception:
                pass  # Ignore exceptions and continue WHILE loop
        time.sleep(2)
    raise TimeoutError(f"Timed out waiting for window containing: '{title_substring}'")


"""Opens Chrome via Windows Run, copies page text, and parses price & trend."""


def fetch_gold_data_from_chrome():
    print("[1/4] Launching Chrome...")
    pyautogui.hotkey("win", "r")
    time.sleep(2)

    # Launch Chrome directly to the target URL
    pyautogui.write(f"chrome {TARGET_URL}", interval=0.02)
    pyautogui.press("enter")
    time.sleep(2)  # Allow Chrome to launch and load the page

    # Wait for Chrome window to focus and allow dynamic JS price ticker to load
    wait_for_window("Chrome", timeout=20)
    print("\tWaiting for live price feed to render...")
    time.sleep(6)

    screenshot = pyautogui.screenshot()
    screenshot.save(os.path.join(OUTPUT_DIR, f"WebPage_{today_date}.png"))

    # Clear clipboard, select all page text, and copy
    pyperclip.copy("")  # Clear clipboard to avoid stale data
    pyautogui.hotkey("ctrl", "a")
    time.sleep(2)
    pyautogui.hotkey("ctrl", "c")
    time.sleep(2)

    # Click neutral area to deselect text and close/minimize browser if desired
    page_text = pyperclip.paste()  # Get the copied text from clipboard
    if not page_text.strip():
        raise RuntimeError("Clipboard is empty. Chrome may not have finished loading.")

    # Capture timestamp immediately upon copying
    timestamp_str = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )  # Timestamp for the report

    # Parse Gold Price and Trend from copied text
    # Typical goldprice.org text contains price like "2,654.30" followed by change like "+12.40" or "-5.10" or arrows ▲/▼
    price_match = re.search(
        r"(\d{1,3},\d{3}\.\d{2})", page_text
    )  # Search for price pattern like 3digits(comma)3digits(dot)2digits
    if price_match:
        gold_price = f"${price_match.group(1)}"  # Format price with dollar sign
        # group(1) returns the first captured group from the regex match, which is the price string
    else:
        gold_price = "Price Not Found"

    # Detect up/down arrow or +/- sign near the price or change indicators
    if price_match:
        # Inspect the 150 characters immediately following the detected price
        snippet = page_text[
            price_match.end() : price_match.end() + 150
        ]  # Get a snippet of text after the price to look for trend indicators
        try:
            if "▲" in snippet or re.search(
                r"\+\d+\.\d+", snippet
            ):  # Check for upward trend indicators or (plus)digits(dot)digits pattern
                comment = "Price is high / trending UP (▲)"
            elif "▼" in snippet or re.search(r"-\d+\.\d+", snippet):
                comment = "Price is low / trending DOWN (▼)"
            else:
                comment = "Price is stable / no clear trend"
        except Exception as e:
            print(f"Error occurred while in capturing the price movement: {e}")

    print(
        f"\tFetched -> Time: {timestamp_str} | Price: {gold_price} | Comment: {comment}"
    )
    return timestamp_str, gold_price, comment


"""Opens Excel, enters row data, saves with today's date, and captures screenshot."""


def record_in_excel_and_capture(timestamp_str, gold_price, comment):
    excel_filename = f"daily_report_{today_date}.xlsx"
    screenshot_filename = f"daily_report_{today_date}.png"

    excel_full_path = os.path.join(OUTPUT_DIR, excel_filename)
    screenshot_full_path = os.path.join(OUTPUT_DIR, screenshot_filename)

    # Remove existing file if re-running on the same day so Save As doesn't prompt overwrite
    if os.path.exists(excel_full_path):
        os.remove(excel_full_path)

    print("[2/4] Launching Microsoft Excel...")
    pyautogui.hotkey("win", "r")
    time.sleep(0.6)
    pyautogui.write("excel", interval=0.03)  # Launch Excel via Windows Run dialog
    pyautogui.press("enter")

    excel_win = wait_for_window("Excel", timeout=20)
    try:
        excel_win.maximize()
        time.sleep(3)
        pyautogui.press("Enter")  # Start with a blank workbook
    except Exception:
        pass
    time.sleep(1.5)

    print("[3/4] Writing headers and fetched data...")
    # Row 1: Headers
    headers = ["Date & Time", "Live Gold Price", "Market Comments"]
    for idx, header in enumerate(
        headers
    ):  # Loop through headers and write them to the first row
        pyautogui.write(
            header, interval=0.02
        )  # Write one by one values stored in headers list
        if idx < len(headers) - 1:
            pyautogui.press("tab")
    pyautogui.press("enter")  # Move to the next row after writing headers
    time.sleep(0.3)

    # Ensure cursor is at Column A of Row 2
    pyautogui.press("home")
    time.sleep(0.2)

    # Row 2: Fetched Data
    row_data = [timestamp_str, gold_price, comment]
    for idx, value in enumerate(row_data):
        pyperclip.copy(value)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.2)
        if idx < len(row_data) - 1:
            pyautogui.press("tab")
    pyautogui.press("enter")
    time.sleep(0.5)

    # Auto-fit columns so text isn't cut off in the screenshot (Alt + H, O, I)
    pyautogui.hotkey("ctrl", "a")
    time.sleep(0.2)
    pyautogui.press("alt")
    pyautogui.press("h")
    pyautogui.press("o")
    pyautogui.press("i")
    time.sleep(0.5)

    print(f"[4/4] Saving Excel workbook to {excel_full_path}...")
    # F12 opens the classic Save As dialog directly in Excel
    pyautogui.press("f12")
    time.sleep(1.2)

    pyperclip.copy(excel_full_path)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.4)
    pyautogui.press("enter")
    time.sleep(2.0)

    # Take final screenshot of the saved Excel sheet
    print(f"Capturing screenshot to {screenshot_full_path}...")
    screenshot = pyautogui.screenshot()
    screenshot.save(screenshot_full_path)

    print("\nAutomation Complete!")
    print(f"Excel File : {excel_full_path}")
    print(f"Screenshot : {screenshot_full_path}")


def close_excel_chrome():
    # Close Excel and chrome windews
    chrome_windows = [w for w in gw.getWindowsWithTitle("chrome")]
    excel_windows = [w for w in gw.getWindowsWithTitle("excel")]
    if chrome_windows:
        for w in chrome_windows:
            w.close()
    if excel_windows:
        for w in excel_windows:
            w.close()


if __name__ == "__main__":
    # Give user 2 seconds to take hands off mouse/keyboard
    print("Starting Daily Gold Report Bot in 3 seconds...")
    time.sleep(2)
    close_excel_chrome()

    try:
        timeStamp, goldPrice, priceVariation = fetch_gold_data_from_chrome()
        record_in_excel_and_capture(timeStamp, goldPrice, priceVariation)
        close_excel_chrome()
    except Exception as err:
        print(f"\n[ERROR] Bot stopped: {err}")
