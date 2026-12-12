"""Check a running local Jekyll site and save both viewport sizes for review."""

import argparse
import json
import shutil
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "_data/lab.json").read_text(encoding="utf-8"))
PAPERS = LAB["publications"]
PAGES = {
    "/": {".paper": min(3, len(PAPERS)), ".event": min(3, len(LAB["events"]))},
    "/Research/": {"section[id^=theme-]": len(LAB["research"]["themes"])},
    "/People/": {".pi-profile": 1, ".people:not(.alumni) .person": len(LAB["members"]),
                 ".alumni .person": len(LAB["alumni"])},
    "/Publications/": {".paper": len(PAPERS)},
    "/LifeintheLab/": {".event": len(LAB["events"])},
}


# Optional for managed networks where only the system trusts the HTTPS proxy.
@lru_cache(maxsize=32)
def fetch_font(url, user_agent):
    with urlopen(Request(url, headers={"User-Agent": user_agent}), timeout=15) as response:
        return response.read(), response.headers["Content-Type"]


def serve_font(route):
    body, mime = fetch_font(route.request.url, route.request.headers["user-agent"])
    route.fulfill(body=body, content_type=mime, headers={"Access-Control-Allow-Origin": "*"})


def check_filters(page):
    def check_count(n):
        assert page.locator(".paper:visible").count() == n, f"Expected {n} visible papers"
        assert page.locator("#count").inner_text().split()[0] == str(n), "Incorrect count"

    query, year = page.locator("#query"), page.locator("#year")
    check_count(len(PAPERS))
    if PAPERS:
        sample = PAPERS[0]
        year.select_option(str(sample["year"]))
        check_count(sum(p["year"] == sample["year"] for p in PAPERS))
        query.fill(sample["title"])
        check_count(sum(p["year"] == sample["year"] and p["title"] == sample["title"]
                        for p in PAPERS))
    query.fill("___unmatched_title___")
    check_count(0)
    query.fill("")
    year.select_option("")
    check_count(len(PAPERS))


def check_header(page, route):
    header = page.locator(".header")
    links = header.locator("a:visible").all()
    hrefs = [link.get_attribute("href") for link in links]
    assert Counter(hrefs) == Counter([*PAGES, "#contact"]), f"{route} header links: {hrefs}"
    expect(header.locator("a.brand:visible")).to_have_attribute("href", "/")
    expect(header.locator('a[aria-current="page"]:visible')).to_have_attribute("href", route)

    rows = Counter()
    for link, href in zip(links, hrefs):
        box = link.bounding_box()
        assert box and box["height"] >= 44, f"{route} small touch target: {href}"
        if href not in ("/", "#contact"):
            rows[round(box["y"])] += 1
    assert 1 not in rows.values(), f"{route} isolated section link: {rows}"

    target = page.url + "#contact"
    header.locator('a[href="#contact"]:visible').click()
    expect(page).to_have_url(target)
    expect(page.locator("footer#contact")).to_be_in_viewport()


def review(browser, args, device, width, height):
    page = browser.new_page(viewport={"width": width, "height": height},
                            is_mobile=device == "mobile", has_touch=device == "mobile")
    if args.system_ca:
        page.route("https://fonts.googleapis.com/**", serve_font)
        page.route("https://fonts.gstatic.com/**", serve_font)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    for route, counts in PAGES.items():
        response = page.goto(f"http://127.0.0.1:{args.port}{route}")
        assert response and response.ok, f"Cannot load {route}"
        page.evaluate("document.fonts.ready")
        if route == "/":
            fonts = page.evaluate("[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family)")
            print(device, "web fonts:", sorted(set(fonts)) or "none (check fallback)")
        for selector, expected in counts.items():
            actual = page.locator(selector).count()
            assert actual == expected, f"{route} {selector}: expected {expected}, found {actual}"
        for img in page.locator("img").all():
            if not img.evaluate("img => img.complete"):
                img.scroll_into_view_if_needed()
            img.evaluate("img => img.decode()")
        page.evaluate("window.scrollTo(0, 0)")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"Overflow: {route}"
        name = route.strip("/") or "Home"
        output = ROOT / "_screenshots" / f"{name}-{device}.png"
        page.screenshot(path=output, full_page=args.full_page)
        if route == "/Publications/":
            check_filters(page)
        check_header(page, route)
        assert not errors, f"{route} JavaScript: {errors}"
        print(f"OK {route} → {output.name}")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    parser.add_argument("--full-page", action="store_true", help="Capture beyond the first screen")
    parser.add_argument("--system-ca", action="store_true", help="Use Python HTTPS for Google Fonts")
    args = parser.parse_args()
    with sync_playwright() as pw:
        chromium = Path(pw.chromium.executable_path)
        browser = pw.chromium.launch(executable_path=None if chromium.exists() else shutil.which("chromium"))
        review(browser, args, "desktop", 1440, 900)
        review(browser, args, "mobile", 390, 844)
        browser.close()
