"""Core screenshot engine — drives Playwright to capture shots."""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

from appshots.config import Config, Shot


def _execute_action(page: Page, action: dict) -> None:
    """Execute a single action on the page."""

    if "click" in action:
        selector = action["click"]
        page.wait_for_selector(selector, timeout=5000)
        page.click(selector)

    elif "type" in action:
        spec = action["type"]
        selector = spec["selector"]
        text = spec["text"]
        page.wait_for_selector(selector, timeout=5000)
        page.fill(selector, text)

    elif "press" in action:
        page.keyboard.press(action["press"])

    elif "wait" in action:
        page.wait_for_timeout(action["wait"])

    elif "js" in action:
        page.evaluate(action["js"])

    elif "scroll" in action:
        spec = action["scroll"]
        x = spec.get("x", 0)
        y = spec.get("y", 0)
        page.evaluate(f"window.scrollBy({x}, {y})")

    elif "navigate" in action:
        path = action["navigate"]
        base = page.url.split("/")[0:3]
        url = "/".join(base) + path
        page.goto(url, wait_until="networkidle", timeout=10_000)

    elif "screenshot_element" in action:
        # Handled separately in _capture_shot
        pass

    elif "hover" in action:
        selector = action["hover"]
        page.wait_for_selector(selector, timeout=5000)
        page.hover(selector)

    else:
        keys = list(action.keys())
        print(f"  ⚠️  Unknown action: {keys}")


def _capture_shot(page: Page, shot: Shot, output_dir: Path) -> Path:
    """Execute actions and capture screenshot."""

    # Run all actions
    for action in shot.actions:
        _execute_action(page, action)

    out_path = output_dir / f"{shot.name}.png"

    # Check if last action wants element screenshot
    element_selector = None
    for action in shot.actions:
        if "screenshot_element" in action:
            element_selector = action["screenshot_element"]

    if element_selector:
        el = page.wait_for_selector(element_selector, timeout=5000)
        if el:
            el.screenshot(path=str(out_path))
        else:
            page.screenshot(path=str(out_path), full_page=shot.full_page)
    else:
        page.screenshot(path=str(out_path), full_page=shot.full_page)

    return out_path


def run(config: Config) -> list[Path]:
    """Run all configured screenshots. Returns list of saved file paths."""

    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    saved: list[Path] = []

    print(f"📸 appshots — capturing {len(config.shots)} screenshots")
    print(f"   Target:  {config.base_url}")
    print(f"   Output:  {output_dir.resolve()}\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        vp = config.viewport
        context = browser.new_context(
            viewport={"width": vp.width, "height": vp.height},
            color_scheme="dark" if config.dark_mode else "light",
        )
        page = context.new_page()

        # Load the app
        try:
            page.goto(config.base_url, wait_until="networkidle", timeout=15_000)
        except Exception as e:
            print(f"❌ Could not connect to {config.base_url}")
            print(f"   Error: {e}")
            print("   Make sure your app server is running.")
            browser.close()
            sys.exit(1)

        print(f"✅ Connected to {config.base_url}\n")

        page.wait_for_timeout(config.wait_after_load)

        for i, shot in enumerate(config.shots, 1):
            # Reset to base URL for each shot (clean state)
            if i > 1:
                page.goto(config.base_url, wait_until="networkidle", timeout=10_000)
                page.wait_for_timeout(config.wait_after_load)

            # Apply per-shot viewport if specified
            if shot.viewport:
                page.set_viewport_size(
                    {"width": shot.viewport.width, "height": shot.viewport.height}
                )
            elif i > 1:
                # Reset to default viewport
                page.set_viewport_size({"width": vp.width, "height": vp.height})

            desc = f" — {shot.description}" if shot.description else ""
            print(f"  [{i}/{len(config.shots)}] {shot.name}{desc}")

            try:
                out_path = _capture_shot(page, shot, output_dir)
                saved.append(out_path)
                print(f"         → {out_path}")
            except Exception as e:
                print(f"         ⚠️  Failed: {e}")

        browser.close()

    print(f"\n✅ Done! {len(saved)}/{len(config.shots)} screenshots saved.\n")

    # Print markdown snippet
    if saved:
        print("📋 Markdown snippet:\n")
        print("## Screenshots\n")
        for shot, path in zip(config.shots, saved):
            label = shot.description or shot.name
            rel = path.as_posix()
            print(f"![{label}]({rel})")
        print()

    return saved
