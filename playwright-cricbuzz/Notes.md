# Cricbuzz Live Score Scraper (Playwright)

A Python automation script using **Playwright (Synchronous API)** to open Cricbuzz, navigate to live cricket scores, capture step-by-step screenshots, extract details for the first listed match, and print a formatted score summary in the console.

---

## What the Script Does

1. **Launches a Headless WebKit Browser:** Starts Playwright in synchronous mode and opens WebKit in headless mode with `no_viewport=True`.
2. **Captures Navigation Screenshots:**
   - Opens `http://www.cricbuzz.com/` (waiting for `domcontentloaded` ) and saves `01_Home Page.png` .
   - Clicks the **Live Cricket Score** link ( `//a[@title="Live Cricket Score"]` ) and saves `02_Live Score Page.png` .
   - Reads the first series/match link text ( `//div[@class="flex flex-col gap-2"]/div[1]/a` ), saves `03_Match Details.png` , clicks into the match, waits 3 seconds ( `3000` ms), and saves `Score.png` .
3. **Extracts Match & Score Data:**
   - Reads the match date from `//div[@class="mt-2"]/a` (first match).
   - Reads raw text from `//div[@class="flex flex-col gap-px"]` (first match), splits by `\n` , strips `\r` and whitespace, skips blank lines and any `"Traceback"` lines, and stores the cleaned lines in `matchDetailsList` .
4. **Prints a Formatted Console Report:**
   - Displays `SERIES` , `DATE` , `VENUE` , `TEAMS` , and `RESULT` .
   - Builds an ASCII table with dynamically calculated column widths for each team and its score.

---

## Features & Techniques Used

### Playwright Features

* **`sync_playwright()` Context Manager:** Manages browser startup, page lifecycle, and clean teardown automatically.
* **WebKit Engine (`sp.webkit.launch`):** Runs automation with WebKit in headless mode (`headless=True`) and passes `--disable-blink-features=AutomationControlled`.
* **Browser Context (`no_viewport=True`):** Creates a context without a fixed viewport constraint.
* **Page Navigation & Waits:** Uses `page.goto(..., wait_until="domcontentloaded")` and `page.wait_for_timeout(3000)` to pause after clicking into a match.
* **Locators & Actions:** Uses XPath selectors (`page.locator(...)`) with `.click()`,    `.inner_text()`, and `.first` to locate elements, trigger clicks, and extract text.
* **Screenshots:** Uses `page.screenshot(path=...)` at each stage to record visual checkpoints.

### Python Features

* **String Cleaning & Filtering:** Uses `.split("\n")`,    `.rstrip("\r").strip()`, and list filtering to clean raw scraped text.
* **Dynamic ASCII Table Formatting:** Computes column widths with `max()` and `len()`, formats borders with `+` and `-`, and left-aligns cells with f-string width specifiers (`:<`).
* **Console Output Formatting:** Uses f-strings and tab characters (`\t`) to align summary fields.

---

## Prerequisites & Setup

```bash
pip install playwright
playwright install webkit
