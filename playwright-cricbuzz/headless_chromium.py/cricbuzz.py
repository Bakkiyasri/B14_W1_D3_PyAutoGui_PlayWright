from playwright.sync_api import sync_playwright
import time
from pathlib import Path

with sync_playwright() as sp:
    print("LIVE EXECUTION STATUS:")
    print("=============")
    print("Opening Cricbuzz website...")
    browser = sp.chromium.launch(
        headless=True,
        channel="chromium",
        args=["--disable-blink-features=AutomationControlled"],
    )
    # Use no_viewport=True so the page fills the maximized window
    context = browser.new_context(
        no_viewport=None, user_agent=("Chrome/131.0.0.0 Safari/537.36")
    )
    page = context.new_page()

    # Launch the url and take screenshot
    page.goto("http://www.cricbuzz.com/", wait_until="domcontentloaded")
    page.screenshot(path="01_Home Page.png")
    print("Home Page SS captured")

    # Click Live score and take screenshot
    page.locator('//a[@title="Live Cricket Score"]').click()
    page.screenshot(path="02_Live Score Page.png")
    print("Live Score Page SS captured")

    # Get the first details of the live match and buffer the scores
    seriesName = page.locator(
        '//div[@class="flex flex-col gap-2"]/div[1]/a'
    ).inner_text()
    page.screenshot(path="03_Match Details.png")
    print("Match Details SS captured")
    page.locator('//div[@class="flex flex-col gap-2"]/div[1]/a').click()
    page.wait_for_timeout(3000)
    page.screenshot(path="Score.png")
    print("Score SS is captured")

    match_date = page.locator('//div[@class="mt-2"]/a').first.inner_text()

    # Fetch details from 1rst record
    matchDetailsList = []
    record1 = page.locator('//div[@class="flex flex-col gap-px"]').first.inner_text()
    for line in record1.split("\n"):
        line = line.rstrip(
            "\r"
        ).strip()  # removes trailing \r and \n characters so strings do not end with a hidden \r.
        if not line or line.startswith("Traceback"):
            continue
        matchDetailsList.append(line)

# print the details in console:
print("\nSCORE DETAILS:")
print("===============")
print(f"SERIES:\t\t{seriesName}")
print(f"DATE:\t\t{match_date}")
print(f"VENUE:\t\t{matchDetailsList[0]}")
print(f"TEAMS:\t\t{matchDetailsList[1]}\tVS\t{matchDetailsList[3]}")
print(f"SCORE:")

# print the score in table format
rows = [
    (matchDetailsList[1], matchDetailsList[2]),
    (matchDetailsList[3], matchDetailsList[4]),
]

# Calculate column widths dynamically from headers and data
team_width = max(len("Team"), *(len(team) for team, _ in rows)) + 2
score_width = max(len("Score"), *(len(score) for _, score in rows)) + 2
border = f"+{'-' * (team_width + 2)}+{'-' * (score_width + 2)}+"
print(border)
print(f"| {'Team':<{team_width}} | {'Score':<{score_width}} |")
print(border)
for team, score in rows:
    print(f"| {team:<{team_width}} | {score:<{score_width}} |")
    print(border)

try:
    if matchDetailsList[5]:
        print(f"RESULT:\t\t{matchDetailsList[5]}")
except Exception as e:
    pass
browser.close
