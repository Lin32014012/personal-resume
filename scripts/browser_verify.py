"""Browser verification: 1920x1080, 1440x900, 390x844, 360x800."""
from playwright.sync_api import sync_playwright
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "http://localhost:8075"
R = []

def log(msg, ok=True):
    R.append(f"  {'PASS' if ok else 'FAIL'}  {msg}")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    viewports = [
        (1920, 1080, "desktop-1920x1080"),
        (1440, 900, "desktop-1440x900"),
        (390, 844, "mobile-390x844"),
        (360, 800, "mobile-360x800"),
    ]

    for w, h, label in viewports:
        is_mobile = w < 769
        ctx = browser.new_context(
            viewport={"width": w, "height": h},
            is_mobile=is_mobile,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)" if is_mobile else None,
        )
        page = ctx.new_page()
        js_errs = []
        page.on("pageerror", lambda e: js_errs.append(str(e)))
        page.goto(URL, wait_until="networkidle")

        # Screenshot
        ss_path = ROOT / "screenshots" / f"{label}.png"
        page.screenshot(path=str(ss_path), full_page=True)
        log(f"{label} screenshot saved")

        # No horizontal scroll
        sw = page.evaluate("document.documentElement.scrollWidth")
        cw = page.evaluate("document.documentElement.clientWidth")
        log(f"{label} no h-scroll ({sw}<={cw})", sw <= cw)

        # Zero JS errors
        log(f"{label} zero JS errors", len(js_errs) == 0)

        # Title
        log(f"{label} title correct", "林健豪" in page.title())

        # Header buttons visible
        btns = page.locator(".header__actions .btn")
        log(f"{label} header buttons ({btns.count()})", btns.count() == 2)

        # Skills grid: desktop=2col, mobile=1col
        cols = page.evaluate("getComputedStyle(document.querySelector('.skills-grid')).gridTemplateColumns")
        if is_mobile:
            log(f"{label} skills single col", " " not in cols.strip() or cols.count("px") <= 1)
        else:
            log(f"{label} skills 2-col", cols.count("px") >= 2)

        # Project card left border
        border = page.evaluate("getComputedStyle(document.querySelector('.project-card')).borderLeftWidth")
        log(f"{label} project accent border ({border})", "4px" in str(border))

        # GitHub link present
        gh = page.locator('a[href*="github.com/Lin32014012/SmartParking"]')
        log(f"{label} GitHub link", gh.count() >= 1)

        # Mobile nav toggle
        if is_mobile:
            toggle = page.locator(".nav__toggle")
            log(f"{label} nav toggle visible", toggle.is_visible())
            toggle.click()
            page.wait_for_timeout(300)
            exp = toggle.get_attribute("aria-expanded")
            log(f"{label} nav opens (aria={exp})", exp == "true")
            page.locator(".nav__link").nth(0).click()
            page.wait_for_timeout(300)
            exp2 = toggle.get_attribute("aria-expanded")
            log(f"{label} nav closes (aria={exp2})", exp2 == "false")

        # No card overflow
        overflow = page.evaluate("""
        (() => { let o=0;
            document.querySelectorAll('.card,.skill-card,.contact-item').forEach(el => {
                if(el.scrollWidth>el.clientWidth+2&&el.clientWidth>0) o++;
            }); return o; })()
        """)
        log(f"{label} no card overflow ({overflow})", overflow == 0)

        ctx.close()

    browser.close()

print("=" * 60)
print("BROWSER VERIFICATION — 4 viewports")
print("=" * 60)
for r in R:
    print(r)
fails = sum(1 for r in R if "FAIL" in r)
print("=" * 60)
print(f"TOTAL: {len(R)-fails} passed, {fails} failed, {len(R)} checks")
