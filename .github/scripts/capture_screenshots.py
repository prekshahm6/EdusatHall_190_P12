import os, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5000"
OUT = Path("screenshots")
OUT.mkdir(exist_ok=True)

def api(page, method, path, data=None):
    response = page.request.fetch(BASE + path, method=method,
        data=json.dumps(data) if data is not None else None,
        headers={"Content-Type": "application/json"})
    payload = response.json()
    if not response.ok:
        raise RuntimeError(f"{method} {path}: {response.status} {payload}")
    return payload

def submit(page, code, description, name):
    data = {
        "reporter_name": name,
        "reporter_contact": "+91 98765 43210",
        "complaint_id": f"COMP-04122026-{code}",
        "description": description,
        "urgency": "Normal"
    }
    result = api(page, "POST", "/api/reports", data)
    assert result["ok"], result
    return result["report"]["report_id"]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=1)
    page.goto(BASE, wait_until="networkidle")
    page.screenshot(path=str(OUT / "9.1-complaint-id-validation-dfa.png"), full_page=True)

    # Seed five distinct categories and routing paths for meaningful dashboards.
    reports = []
    reports.append(submit(page, "ABC1234", "Dirty tables and an unhygienic kitchen.", "Asha Kumar"))
    reports.append(submit(page, "HJK1234", "The cooking oil appears mixed with chemicals.", "Rahul Das"))
    reports.append(submit(page, "OPQ1234", "I found a piece of glass in my food.", "Meera Rao"))
    reports.append(submit(page, "UVW1234", "The packet has the wrong ingredients label.", "Nisha Shah"))
    reports.append(submit(page, "ZZZ0001", "The waiter was rude and service was delayed.", "Arjun Nair"))

    # Figure 9.2: real UI submission with live validation and classification.
    page.goto(BASE, wait_until="networkidle")
    page.locator("#reporter-name").fill("Kavya Demo")
    page.locator("#complaint-id").fill("COMP-04122026-XYZ1234")
    page.locator("#description").fill("I found a piece of glass in my food.")
    page.locator("#urgency").select_option(label="Normal")
    page.wait_for_timeout(500)
    page.locator("#complaint-form button[type=submit]").click()
    page.locator("#submit-message").wait_for(state="visible")
    page.wait_for_timeout(500)
    page.screenshot(path=str(OUT / "9.2-complaint-submission-classification.png"), full_page=True)

    # User dashboard
    page.get_by_role("button", name="User dashboard").click()
    page.wait_for_timeout(500)
    page.screenshot(path=str(OUT / "9.3-user-dashboard.png"), full_page=True)

    # Handler dashboard; move one assigned item through its lifecycle.
    page.get_by_role("button", name="Handler dashboard").click()
    page.wait_for_timeout(500)
    page.screenshot(path=str(OUT / "9.4-handler-dashboard.png"), full_page=True)

    # Routing management
    page.get_by_role("button", name="Routing management").click()
    page.wait_for_timeout(500)
    page.screenshot(path=str(OUT / "9.5-routing-management.png"), full_page=True)

    # Analytics
    page.get_by_role("button", name="Analytics").click()
    page.wait_for_timeout(1200)
    page.screenshot(path=str(OUT / "9.6-analytics-dashboard.png"), full_page=True)

    # A separate validation evidence screenshot with invalid and then valid ID.
    page.get_by_role("button", name="New complaint").click()
    page.locator("#complaint-id").fill("COMP-04122026-AB1234")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "9.1a-invalid-identifier-rejected.png"), full_page=True)
    page.locator("#complaint-id").fill("COMP-04122026-ABC1234")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "9.1b-valid-identifier-accepted.png"), full_page=True)

    browser.close()
print("Captured screenshots:", ", ".join(sorted(p.name for p in OUT.glob("*.png"))))
