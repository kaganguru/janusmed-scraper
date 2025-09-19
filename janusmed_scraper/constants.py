from __future__ import annotations

JANSUMED_BASE = "https://janusmed.se"

# Index pages in English path; document pages switch to Swedish subpaths
INDEX_MAP = {
    "lactation": f"{JANSUMED_BASE}/content/lactation/",
    "birthdefect": f"{JANSUMED_BASE}/content/birthdefect/",
}

# a-z + å, ä, ö + digits 0-9
INDEX_CHARS = [
    "a","b","c","d","e","f","g","h","i","j","k","l","m","n","o","p","q","r","s","t","u","v","w","x","y","z",
    "å","ä","ö",
    "0","1","2","3","4","5","6","7","8","9",
]

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0.0.0 Safari/537.36"
)


