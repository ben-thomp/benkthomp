"""Markdown to safe HTML, shared by every page that shows Markdown.

Raw HTML is escaped and unsafe links are dropped. Relative links and images are
pointed at the repo on GitHub that the text came from.
"""

import re
from collections.abc import Sequence
from urllib.parse import quote

from markdown_it import MarkdownIt
from markdown_it.token import Token

from benkthomp.github import GITHUB_USER, repo_url

_ABSOLUTE = re.compile(r"^([a-z][a-z0-9+.-]*:|//|#)", re.IGNORECASE)
_MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def render(text: str, repo: str) -> str:
    """Renders a whole document, such as a README."""
    return _to_html(_MD.parse(text), repo)


def render_inline(text: str, repo: str) -> str:
    """Renders one line, such as a list item: bold, code and links, no blocks."""
    return _to_html(_MD.parseInline(text), repo)


def _to_html(tokens: Sequence[Token], repo: str) -> str:
    for token in tokens:
        _point_at_github(token, repo)
    return _MD.renderer.render(tokens, _MD.options, {})


def _point_at_github(token: Token, repo: str) -> None:
    for child in token.children or []:
        _point_at_github(child, repo)
    attr = {"link_open": "href", "image": "src"}.get(token.type)
    value = token.attrGet(attr) if attr else None
    if not isinstance(value, str) or not value or _ABSOLUTE.match(value):
        return
    relative = value[2:] if value.startswith("./") else value.lstrip("/")
    if attr == "src":
        base = f"https://raw.githubusercontent.com/{GITHUB_USER}/{repo}/HEAD/"
        token.attrSet("src", base + quote(relative))
    else:
        token.attrSet("href", repo_url(repo, relative))
