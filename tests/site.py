"""Run against the docs server, or pass the deployed URL."""

from pathlib import Path
import sys
from playwright.sync_api import sync_playwright, expect

url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8137/"
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--enable-unsafe-swiftshader"])
    page = browser.new_page(reduced_motion="reduce")
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "response",
        lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None,
    )
    page.set_default_timeout(10000)
    get = page.locator
    click = page.click
    page.goto(url)
    expect(get("#labels button")).to_have_count(4)
    assert page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')
    image = get('meta[property="og:image"]').get_attribute("content")
    assert Path("docs/assets", image.split("/assets/")[1]).exists()
    page.focus("canvas")
    for key in ["ArrowDown", "ArrowRight", "+", "-"]:
        page.keyboard.press(key)
    for id in ["plus", "minus", "reset", "expand", "expand", "tags", "tags", "xray"]:
        click("#" + id)
    assert get("#xray").get_attribute("aria-pressed") == "true"
    get("#explode").press("End")
    expect(get("output")).to_have_text("100%")
    get("#explode").press("Home")
    click("#xray")
    click("#units")
    expect(get("#size")).to_have_text("8.071 in")
    click("canvas")
    expect(get("#panel")).to_be_visible()
    page.keyboard.press("Escape")
    click("#labels button:first-child")
    click("#content a:first-of-type")
    expect(get(".sheet svg")).to_be_visible()
    for i in range(1, 12):
        get("#sheet").select_option(str(i))
        expect(get(".sheet")).to_contain_text("BP-%02d" % i)
        expect(get(".sheet [data-mm]").first).to_contain_text(" in")
    for id in ["marks", "larger", "smaller", "convert"]:
        click("#" + id)
    expect(get(".annotation")).to_be_hidden()
    click('a[href="#print"]')
    get("#paper").select_option("Letter")
    expect(get("#template a")).to_have_attribute("href", "downloads/Letter.pdf")
    get("#check").fill("49")
    expect(get("#result")).to_contain_text("102.04")
    get("#check").fill("50")
    expect(get("#result")).to_contain_text("checks out")
    click('nav a[href="#assembly"]')
    click("#done")
    page.reload()
    expect(get("#done")).to_be_checked()
    for i in range(2, 11):
        get("#step").select_option(str(i))
        expect(get("#step")).to_have_value(str(i))
        expect(get("#content img")).to_be_visible()
    click('a[href="#help"]')
    for item in get("summary").all():
        item.click()
    click('nav a[href="#simulator"]')
    get("#dest").select_option("F-042")
    expect(get("#readout")).to_have_text("F-042")
    get("#light").press("ArrowLeft")
    get("#volume").press("ArrowRight")
    click("#go")
    expect(get("#state")).to_contain_text("Back in F-042")
    click('header a[href="#downloads"]')
    # The page changes on hashchange, which can come after the click returns.
    expect(get("#content a[download]").nth(1)).to_be_visible()
    links = get("#content a[download]").evaluate_all("els=>els.map(e=>e.href)")
    assert len(set(links)) == 62, len(links)
    for link in links:
        r = page.request.get(link)
        assert (
            r.ok
            and r.body() == Path("docs/downloads", link.split("/")[-1]).read_bytes()
        ), link
    print(len(links), "downloads match", flush=True)
    for width, height in [(1024, 768), (768, 1024), (390, 844), (320, 620)]:
        page.set_viewport_size(dict(width=width, height=height))
        click('nav a[href="#workbench"]')
        click("#parts")
        expect(get("#panelTitle")).to_have_text("Parts")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        click("#close")
        click("[data-page=help]")
        click("#close")
        click('header a[href="#downloads"]')
        click('#content a[href="#shopping"]')
        expect(get("#panelTitle")).to_have_text("Shopping list")
        expect(get(".shopping li")).to_have_count(13)
        assert "undefined" not in get(".shopping").inner_text()
        assert get("#panel").evaluate("e=>e.scrollWidth<=e.clientWidth+1"), width
        for href in ["assembly", "blueprints", "simulator", "downloads"]:
            click('header a[href="#' + href + '"]')
            expect(get("#panelTitle")).to_have_text(href.title())
            assert get("#panel").evaluate("e=>e.scrollWidth<=e.clientWidth+1"), (
                width,
                href,
            )
        print(width, "layout pass", flush=True)
    assert not errors, errors
    browser.close()
    print("Browser checks passed")
