from __future__ import annotations

from bs4 import BeautifulSoup
import re


def extract_dokument_links(index_html: str) -> list[str]:
	"""Return absolute or root-relative hrefs for links under the 'Dokument' header.

	For robustness, we first try the semantic 'Dokument' section; if that fails,
	we fall back to picking anchors that match the document URL patterns, which
	look like '/amning/<Title>' or '/fosterpaverkan/<Title>'. We explicitly
	exclude '/lakemedel/' and '/substans/' items.
	"""
	soup = BeautifulSoup(index_html, "lxml")

	# Prefer anchors directly under the 'Dokument' section if we can find it
	header = None
	for tag_name in ["h2", "h3", "h4"]:
		header = soup.find(tag_name, string=lambda s: isinstance(s, str) and s.strip().lower() == "dokument")
		if header:
			break

	hrefs: list[str] = []
	seen: set[str] = set()

	def push(href: str) -> None:
		if not href or href in seen:
			return
		seen.add(href)
		hrefs.append(href)

	if header:
		section = header.find_next(lambda el: el.name in {"ul", "ol", "div", "section"})
		if section:
			for a in section.select("a[href]"):
				h = a.get("href", "").strip()
				if "/lakemedel/" in h or "/substans/" in h:
					continue
				if re.match(r"^/(amning|fosterpaverkan)/[^/\s]+$", h):
					push(h)

	# Fallback: scan all anchors with regex
	if not hrefs:
		for a in soup.select("a[href]"):
			h = a.get("href", "")
			if "/lakemedel/" in h or "/substans/" in h:
				continue
			if re.match(r"^/(amning|fosterpaverkan)/[^/\s]+$", h):
				push(h)

	return hrefs


def extract_document_box(document_html: str) -> dict:
	"""Extract the boxed content area as HTML and plain text.

	We target the prominent boxed card on Janusmed document pages. We detect common
	container classes and fallback to the first <article> or main content area.
	"""
	soup = BeautifulSoup(document_html, "lxml")

	# Try precise container used on Janusmed: article card-wrapper
	candidates = []
	candidates.extend(soup.select('article[data-cy*="-card-"] .card-wrapper'))
	# Other common containers for the box (fallbacks)
	candidates.extend(soup.select("div.box, div.content-box, div.card, article .box"))

	# Fallbacks
	if not candidates:
		main = soup.find("main") or soup.find("article") or soup.find("div", id="content")
		if main:
			candidates = [main]

	node = candidates[0] if candidates else soup

	# Remove navigation and extraneous links inside the box if any
	for rm in node.select("nav, header .breadcrumbs, .share, .print, script, style"):
		rm.decompose()

	html = str(node)
	text = node.get_text("\n", strip=True)

	# Extract simple fields often present in the box
	title = soup.find(["h1", "h2"])  # page title

	return {
		"title": title.get_text(strip=True) if title else None,
		"box_html": html,
		"box_text": text,
	}


