"""Mark the text that a change adds or changes, by comparing two HTML renderings of a page.

A page is compared in units: each paragraph and heading, each list item and each table row.
A unit in the new page whose text is not in the old page is marked. Deleted text is not shown.
"""

from bs4 import BeautifulSoup, NavigableString

GREEN = "rgb(211,241,167)"
INLINE = {"a", "abbr", "b", "br", "code", "em", "i", "img", "kbd", "mark", "s", "span", "strong", "sub", "sup", "u"}


def _units(soup):
    units = []
    for element in soup.find_all(recursive=False):
        if element.name in ("ul", "ol"):
            units += element.find_all("li")
        elif element.name == "table":
            units += element.find_all("tr")
        elif element.name == "div":
            units += _units(element)
        else:
            units.append(element)
    return units


def _key(element):
    return element.name + "|" + " ".join(element.get_text(" ").split())


def mark_changes(new_html, old_html, mark):
    """Return new_html with mark(soup, unit) applied to each added or changed unit."""
    new = BeautifulSoup(new_html, "html.parser")
    old_keys = {_key(unit) for unit in _units(BeautifulSoup(old_html, "html.parser"))}
    count = 0
    for unit in _units(new):
        if _key(unit) not in old_keys:
            mark(new, unit)
            count += 1
    return str(new), count


def mark_with_class(soup, unit):
    """For the HTML help: the stylesheet gives the class a green background."""
    unit["class"] = unit.get("class", []) + ["changed"]


def _wrap_inline(soup, element):
    run = []

    def flush():
        if run and "".join(str(c) for c in run).strip():
            span = soup.new_tag("span", style=f"background-color: {GREEN};")
            run[0].insert_before(span)
            for child in run:
                span.append(child.extract())
        run.clear()

    for child in list(element.children):
        if isinstance(child, NavigableString) or child.name in INLINE:
            run.append(child)
        else:
            flush()
            if child.name in ("p", "td", "th"):
                _wrap_inline(soup, child)
    flush()


def mark_with_span(soup, unit):
    """For Confluence: the same span that the Confluence editor writes for a text highlight."""
    if unit.name == "tr":
        for cell in unit.find_all(["td", "th"], recursive=False):
            _wrap_inline(soup, cell)
    else:
        _wrap_inline(soup, unit)
