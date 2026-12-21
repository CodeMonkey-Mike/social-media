"""Open Instagram's "Create new post" composer from the home page: one copy for the three IG posters (single image,
reel, carousel) and the read-only diagnostic.

Instagram has had two sidebars, and both are handled:
- From 2026-12-21: the Create button is gone. A sidebar item labelled "Post" (an `<a href="#">` holding
  `svg[aria-label="Post"]`) opens the composer straight away, its file input already in place. Clicking a "Post"
  link again there would hit that same sidebar item behind the open dialog, so this layout skips the menu step.
- Before: a "Create" button opened a small menu, and its "Post" item opened the composer.

Before 2026-12-21 each poster kept its own copy of the old flow; the new sidebar timed all of them out at
`text="Create"` on 2026-12-21, after a clean login and duplicate check.
"""
from __future__ import annotations

import re
from typing import Any, Callable

Click = Callable[[Any, Any], None]

# The sidebar control that starts a new post, newest layout first: (selector, opens the composer by itself).
CREATE_BUTTONS: tuple[tuple[str, bool], ...] = (
    ('a:has(svg[aria-label="Post"])', True),
    ('a[href="/create/select-type/"]', False),
    ('[aria-label="New post"]', False),
    ('[aria-label="Create"]', False),
    ('text="Create"', False),
)
COMPOSER_FILE_INPUT = 'input[type="file"]'
MENU_POST = re.compile(r"^Post$")


def find_create_button(page: Any) -> tuple[str, bool, Any]:
    """The first sidebar control that is on the page: its selector, whether it opens the composer by itself, and
    its locator. Raises when there is none, before anything is clicked."""
    for selector, opens_composer in CREATE_BUTTONS:
        el = page.locator(selector).first
        if el.count() > 0:
            return selector, opens_composer, el
    raise RuntimeError("Instagram's sidebar has no Post or Create button (nothing was posted). "
                       "Run scripts/_diag_ig_create.py to see what it has now.")


def composer_open(page: Any) -> bool:
    return page.locator(COMPOSER_FILE_INPUT).count() > 0


def click_menu_post(page: Any, click: Click) -> bool:
    """Old sidebar: the "Post" item of the menu that Create opened. False when the menu has none."""
    item = page.get_by_role("link", name=MENU_POST).or_(page.get_by_role("button", name=MENU_POST)).first
    if item.count() == 0:
        item = page.locator("a, button, span, div").filter(has_text=MENU_POST).first
    if item.count() == 0:
        return False
    click(page, item)
    return True


def open_new_post_dialog(page: Any, click: Click, settle_ms: int = 2000) -> None:
    """Click the sidebar control, then the menu's "Post" item if that control only opened a menu. The caller then
    waits for the file input, as before."""
    selector, opens_composer, button = find_create_button(page)
    print(f"  Found via: {selector}")
    click(page, button)
    page.wait_for_timeout(settle_ms)
    if opens_composer or composer_open(page):
        return
    if click_menu_post(page, click):
        print("  Clicked Post \u2713")
    page.wait_for_timeout(1500)
