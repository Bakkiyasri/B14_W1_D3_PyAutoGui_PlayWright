# Gold Rate Tracker Bot ( `pyautogui` )

Automates opening live gold rate data in Google Chrome, parsing the current price and short-term movement, logging a row into a dated Excel workbook ( `daily_report_YYYY-MM-DD.xlsx` ), and saving a screenshot ( `daily_report_YYYY-MM-DD.png` ) in the script's directory.

## Setup & Usage

1. Install the required packages on Windows with Google Chrome and Microsoft Excel installed:

   ```bash
   pip install pyautogui pyperclip pygetwindow pillow

## How It Works

1. **Startup grace period (`__main__`)**: Waits 2 seconds so you can move your hands off the mouse and keyboard before automation starts.
2. **Browser fetch & parse (`fetch_gold_data_from_chrome`)**: Opens Chrome via Windows Run (`win + r`) to `TARGET_URL`, waits for the page to render, copies all text via `pyperclip`, parses the first comma-formatted decimal price (`\d{1,3},\d{3}\.\d{2}`) and nearby trend indicators (`▲`, `▼`, `+`, or `-`), and timestamps the capture.
3. **Excel entry, save & screenshot (`record_in_excel_and_capture`)**: Removes any existing same-day `.xlsx` report to avoid overwrite prompts, launches Excel with `excel /e`, enters headers and the fetched row, auto-fits columns (`Alt` -> `H` -> `O` -> `I`), saves via `F12`, and saves a full-screen `.png` screenshot.

## Functions

* **`wait_for_window(title_substring, timeout=20)`**: Polls matching windows every `2s` via `pygetwindow`, restores minimized windows, brings the target window to focus, and raises `TimeoutError` if not found within `timeout` seconds.

* **`fetch_gold_data_from_chrome()`**: Launches Chrome to `TARGET_URL`, waits for dynamic content to load, copies page text using `pyperclip`, extracts `gold_price` and `comment` with regular expressions, and returns `(timestamp_str, gold_price, comment)`.

* **`record_in_excel_and_capture(timestamp_str, gold_price, comment)`**: Deletes any pre-existing `daily_report_YYYY-MM-DD.xlsx` in `OUTPUT_DIR`, opens Excel (`excel /e`), writes headers and row data, auto-fits columns, saves via `F12`, and writes `daily_report_YYYY-MM-DD.png`.

* **`close_excel_chrome()`**: to close the excel and chrome browser befor and after execution

## How `pyautogui` Is Used

* **Keyboard shortcuts (`pyautogui.hotkey`)**: Triggers `win + r` (Run dialog),  `ctrl + a` (select all),  `ctrl + c` (copy),  `ctrl + v` (paste), and `ctrl + home` (move to cell `A1`).

* **Text typing (`pyautogui.write`)**: Types commands (`chrome <TARGET_URL>`,  `excel /e`) and column headers using per-character `interval` delays.

* **Key presses (`pyautogui.press`)**: Sends `enter`,  `tab`,  `home`,  `f12` (Save As), and ribbon navigation keys (`alt`,  `h`,  `o`,  `i`) to auto-fit columns.

* **Screen capture (`pyautogui.screenshot`)**: Captures the desktop after saving the workbook and saves the image to `screenshot_full_path`.

## Error Handling

* **Window & maximize guards**: `wait_for_window` ignores transient `restore()`/`activate()` exceptions while polling until `timeout`, and `excel_win.maximize()` is wrapped in `try...except` so maximization failures do not abort execution.

* **Validation guards**: Raises `TimeoutError` if a target window does not appear before `timeout` and `RuntimeError` if copied clipboard text is empty.

* **Top-level exception handler**: The `__main__` block wraps execution in `try...except Exception as err:` and prints `[ERROR] Bot stopped: <error>`.
- **Top-level exception handler**: The `__main__` block wraps execution in `try...except Exception as err:` and prints `[ERROR] Bot stopped: <error>`.