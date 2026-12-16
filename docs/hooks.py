"""MkDocs hook: keep links to pages that were merged into other pages working."""

from pathlib import Path
from typing import Any

REDIRECTS = {
    "api-coverage": "upstream-conformance/",
    "callbacks": "keyboards/",
    "commands": "filters/#command",
    "custom-filters": "filters/#custom",
    "dependency-injection": "middleware/#context",
    "magic-filter": "filters/#f",
    "rate-limits": "errors/#limits",
    "research": "upstream-conformance/",
    "router": "handlers/",
    "subscriptions": "webhook/",
    "reference/callback-query": "reference/types/#callback",
    "reference/message": "reference/types/#messages",
    "reference/router": "reference/dispatcher/",
    "reference/updates": "reference/types/#updates",
}

PAGE = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Страница перемещена</title>
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={url}">
</head>
<body><a href="{url}">Страница перемещена</a></body>
</html>
"""


def on_post_build(config: Any, **_: Any) -> None:
    for old, new in REDIRECTS.items():
        target = Path(config["site_dir"], old, "index.html")
        target.parent.mkdir(parents=True, exist_ok=True)
        url = "../" * (old.count("/") + 1) + new
        target.write_text(PAGE.format(url=url), encoding="utf-8")
