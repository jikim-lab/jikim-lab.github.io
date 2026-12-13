"""Check a running local Jekyll site and save both viewport sizes for review."""

import argparse
import json
import re
import shutil
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "_data/lab.json").read_text(encoding="utf-8"))
PAPERS = LAB["publications"]
PAGES = {
    "/": {".paper": min(3, len(PAPERS)), ".event": min(3, len(LAB["events"]))},
    "/Research/": {"section[id^=theme-]": len(LAB["research"]["themes"]),
                   ".approach": len(LAB["research"]["methods"])},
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
    expect(page.locator('input[type="search"], #query')).to_have_count(0)
    year, reset = page.locator("#year"), page.locator("#reset-filters")
    groups = {"type": ("article", "review"), "role": ("lead", "co-author")}
    buttons = {v: page.locator(f'button[data-filter="{k}"][data-value="{v}"]')
               for k, values in groups.items() for v in values}

    def check(selected_year="", **filters):
        kind, role = filters.get("type"), filters.get("role")
        expected = [f"https://doi.org/{p['doi']}" for p in PAPERS
                    if (not selected_year or str(p["year"]) == selected_year)
                    and (not kind or p["type"] == kind)
                    and (not role or role == ("lead" if p["lab_leads"] else "co-author"))]
        links = page.locator(".paper:visible a").evaluate_all("links => links.map(a => a.href)")
        assert links == expected, f"Incorrect papers for {kind}, {role}, {selected_year}"
        assert page.locator("#count").inner_text().split()[0] == str(len(expected)), "Incorrect count"
        assert page.locator("#no-results").is_visible() == (not expected), "Incorrect empty state"
        if expected:
            first_paper = page.locator(".paper:visible").first.bounding_box()
            toolbar = page.locator(".filters").bounding_box()
            assert abs(first_paper["y"] - toolbar["y"] - toolbar["height"]) < 1, "Gap after filters"
        expect(year).to_have_value(selected_year)
        assert reset.is_visible() == bool(filters or selected_year), "Incorrect reset visibility"
        for value, button in buttons.items():
            expect(button).to_have_attribute("aria-pressed", str(value in filters.values()).lower())

    check()
    for key, (first, second) in groups.items():
        for value in (first, second):
            buttons[value].click()
            check(**{key: value})
        buttons[second].click()
        check()
    if PAPERS:
        selected = str(PAPERS[0]["year"])
        year.select_option(selected)
        check(selected)
        buttons["article"].click()
        for role in groups["role"]:
            buttons[role].click()
            check(selected, type="article", role=role)
        buttons["review"].click()
        check(selected, type="review", role="co-author")
        reset.click()
        check()


def check_home(page, capture):
    heading = page.locator(".hero-copy h1")
    image = page.locator(".hero-art img")
    expect(heading).to_be_visible()
    title = heading.bounding_box()
    elements = [(heading, title)]
    if image.count():
        expect(image).to_be_in_viewport()
        art = image.bounding_box()
        width = page.evaluate("document.documentElement.clientWidth")
        assert abs(art["x"]) < 1 and abs(art["width"] - width) < 1, "Hero must span the viewport"
        assert title["y"] >= art["y"] + art["height"] - 1, "Hero title must follow the image"
        elements.append((image, art))

    page.evaluate("window.scrollTo({top: innerHeight * 0.55, behavior: 'instant'})")
    if capture:
        page.screenshot(path=capture)
    offset = page.evaluate("window.scrollY")
    assert offset > 0, "Home did not scroll"
    for element, before in elements:
        moved = before["y"] - element.bounding_box()["y"]
        assert abs(moved - offset) < 1, f"{element} did not scroll with the page"
    page.evaluate("window.scrollTo(0, 0)")


def check_research(page, device):
    viewer = page.locator(".plate-view")
    research = LAB["research"]
    assert not re.search(r"\bAI\b", page.locator("main").inner_text(), re.I)
    expect(page.locator(".interests .plate-credit, .plate-view .plate-credit")).to_have_count(0)
    credit = page.locator("#our-approach + .plate-credit")
    source = next(theme["credit"] for theme in research["themes"] if theme.get("credit"))
    expect(credit).to_have_text("Allen Institute for Brain Science, CCFv3 (25 µm)", use_inner_text=True)
    links = credit.locator("a")
    expect(links).to_have_count(2)
    expect(links.first).to_have_attribute("href", source["atlas"])
    expect(links.first).to_have_accessible_description(re.compile(re.escape(source["publication"])))
    expect(links.last).to_have_attribute("href", source["data"])
    sections = page.locator(".interest-grid section, .approach")
    items = research["themes"] + research["methods"]
    expect(sections).to_have_count(len(items))
    approach = page.locator("#our-approach")
    approach.evaluate("section => section.scrollIntoView()")
    columns = 2 if device == "mobile" else 4
    positions = approach.locator(".approach").evaluate_all("cards => cards.map(c => c.offsetLeft)")
    assert len(set(positions)) == min(columns, len(research["methods"])), f"Unexpected columns on {device}"
    if len(research["methods"]) == 8:
        for title in approach.locator("h2, h3").all():
            expect(title).to_be_in_viewport(ratio=1)
    for i, item in enumerate(items):
        section = sections.nth(i)
        expect(section.locator(":scope > :is(h2, h3)")).to_have_text(item["title"])
        if "selected_work" in item:
            expect(section.locator(".selected-work h3")).to_have_text("Selected work")
            links = section.locator(".selected-work a:visible")
            expect(links).to_have_count(len(item["selected_work"]))
            for j, work in enumerate(item["selected_work"]):
                expect(links.nth(j)).to_have_attribute("href", f"https://doi.org/{work['doi']}")
        if not item.get("image"):
            continue
        image = section.locator("img")
        src = urlsplit(image.get_attribute("src"))
        assert src.path == item["image"]
        method_illustration = i >= len(research["themes"]) and item["illustration"]
        if method_illustration:
            assert src.fragment == "thumbnail", f"Expected unlabelled thumbnail for {item['title']}"
        prefix = "AI-generated illustration. " if item["illustration"] else ""
        expect(image).to_have_attribute("alt", prefix + item["alt"])
        position = {"left": "0% 50%", "center": "50% 50%", "right": "100% 50%"}[item.get("imagePosition", "center")]
        expect(image).to_have_css("object-position", position)
        if i >= len(research["themes"]) and not item["illustration"]:
            expect(section.locator(".approach-original")).to_have_attribute("href", item["image"])
            continue
        button = section.locator(".plate-zoom")
        if device == "mobile":
            button.tap()
        else:
            button.press("Enter")
        expect(viewer).to_be_visible()
        expect(viewer.locator("h2")).to_have_text(item["title"])
        zoom = viewer.locator("img")
        zoom_src = urlsplit(zoom.get_attribute("src"))
        assert zoom_src.path == item.get("detailImage", item["image"])
        if method_illustration:
            assert not zoom_src.fragment and zoom_src.query == src.query, f"Check labels for {item['title']}"
        zoom.evaluate("img => img.decode()")
        expect(zoom).to_have_attribute("alt", prefix + item["alt"])
        expect(zoom).to_have_css("object-position", position)
        assert not re.search(r"\bAI\b", viewer.inner_text(), re.I)
        expect(viewer.locator("a:visible")).to_have_count(0)
        if device == "mobile":
            viewer.locator("button").tap()
        else:
            page.keyboard.press("Escape")
        expect(viewer).to_be_hidden()
        expect(button).to_be_focused()


def check_albums(page, device):
    events = LAB["events"]
    years = list(dict.fromkeys(e["date"][:4] or "Undated" for e in events))
    expect(page.locator(".life-years a")).to_have_text(years)
    albums = page.locator(".event")
    expect(albums.locator("h2")).to_have_text([e["title"] for e in events])
    actual = albums.evaluate_all("""rows => rows.map(row =>
        Array.from(row.querySelectorAll('img'), img => ({
            src: img.getAttribute('src'), alt: img.alt,
            width: img.naturalWidth, height: img.naturalHeight
        })))""")
    expected = [[{k: img[k] for k in ("src", "alt", "width", "height")}
                 for img in e["images"]] for e in events]
    assert actual == expected, "Check event photos, their order, alt text and dimensions"

    viewer = page.locator(".album-view")
    for multiple in (True, False):
        index = next((i for i, e in enumerate(events)
                      if e["images"] and (len(e["images"]) > 1) == multiple), None)
        if index is None:
            continue
        event = events[index]
        link = albums.nth(index).locator(".photos a").first
        if device == "mobile":
            link.tap()
        else:
            link.press("Enter")
        expect(viewer).to_be_visible()
        expect(page.locator(".back-to-top")).to_be_hidden()
        expect(viewer.locator("h2")).to_have_text(event["title"])
        expect(viewer.locator("img")).to_have_attribute("src", event["images"][0]["src"])
        assert viewer.locator(".album-controls").is_visible() == multiple
        if multiple:
            page.keyboard.press("ArrowLeft")
            expect(viewer.locator("img")).to_have_attribute("src", event["images"][-1]["src"])
            viewer.locator('[data-step="1"]').click()
            expect(viewer.locator("img")).to_have_attribute("src", event["images"][0]["src"])
        page.keyboard.press("Escape")
        expect(viewer).to_be_hidden()
        expect(link).to_be_focused()


def check_back_to_top(page, route, device):
    back = page.get_by_role("link", name="Back to top", exact=True)
    if route not in ("/People/", "/Publications/", "/LifeintheLab/"):
        expect(back).to_have_count(0)
        return
    expect(back).to_have_attribute("href", "#top")
    expect(back).to_be_in_viewport(ratio=1)
    start = back.bounding_box()
    if route == "/LifeintheLab/":
        page.locator(".life-years a").last.click()
    else:
        page.evaluate("scrollTo(0, document.documentElement.scrollHeight / 2)")
    assert page.evaluate("scrollY > 0")
    assert start == back.bounding_box(), "Back to top should stay fixed"
    if device == "mobile":
        back.tap()
    else:
        back.press("Enter")
    assert page.evaluate("scrollY === 0")


def check_header(page, route):
    header = page.locator(".header")
    links = header.locator("a:visible").all()
    hrefs = [link.get_attribute("href") for link in links]
    assert Counter(hrefs) == Counter([*PAGES, "#contact"]), f"{route} header links: {hrefs}"
    brand = header.locator("a.brand:visible")
    expect(brand).to_have_attribute("href", "/")
    lab = LAB["lab"]
    expect(brand).to_have_accessible_name(f"{lab['name']} home, {lab['university']} {lab['department']}")
    expect(brand.locator(".brand-name")).to_have_text("JAE-ICK KIM LAB")
    expect(brand.locator(".brand-affiliation")).to_have_text(lab["department"])
    expect(brand.get_by_alt_text(lab["university"])).to_be_visible()
    expect(brand.locator('svg.brand-wave[aria-hidden="true"]')).to_be_visible()
    expect(header.locator('a[aria-current="page"]:visible')).to_have_attribute("href", route)

    rows = Counter()
    for link, href in zip(links, hrefs):
        box = link.bounding_box()
        assert box and box["height"] >= 44, f"{route} small touch target: {href}"
        if href not in ("/", "#contact"):
            rows[round(box["y"])] += 1
    assert 1 not in rows.values(), f"{route} isolated section link: {rows}"

    target = page.url.split("#")[0] + "#contact"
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
        uses_lora = route in ("/People/", "/LifeintheLab/")
        loaded = page.evaluate("[...document.fonts].some(f => f.family === 'Lora' && f.status === 'loaded')")
        assert loaded == uses_lora, f"{route} unexpected Lora loading state"
        headings = page.locator("main :is(h1, h2, h3)")
        families = headings.evaluate_all("els => els.map(e => getComputedStyle(e).fontFamily.split(',')[0])")
        assert set(families) == ({"Lora"} if uses_lora else {"Newsreader"}), f"{route} heading fonts: {set(families)}"
        if route == "/":
            fonts = page.evaluate("[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family)")
            print(device, "web fonts:", sorted(set(fonts)) or "none (check fallback)")
        for selector, expected in counts.items():
            actual = page.locator(selector).count()
            assert actual == expected, f"{route} {selector}: expected {expected}, found {actual}"
        if ".paper" in counts:
            authors = [", ".join(p["authors"]) for p in PAPERS[:counts[".paper"]]]
            expect(page.locator(".paper .authors:visible")).to_have_text(authors, use_inner_text=True)
        for img in page.locator("img").all():
            if not img.evaluate("img => img.complete"):
                img.scroll_into_view_if_needed()
            img.evaluate("img => img.decode()")
        page.evaluate("window.scrollTo(0, 0)")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"Overflow: {route}"
        name = route.strip("/") or "Home"
        output = ROOT / "_screenshots" / f"{name}-{device}.png"
        page.screenshot(path=output, full_page=args.full_page)
        if route == "/":
            check_home(page, None if args.full_page else output.with_name(f"Home-scroll-{device}.png"))
        if route == "/Publications/":
            check_filters(page)
        if route == "/Research/":
            check_research(page, device)
        if route == "/LifeintheLab/":
            check_albums(page, device)
        check_back_to_top(page, route, device)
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
