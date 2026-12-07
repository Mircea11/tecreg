# Import tools for file access, pattern recognition and HTML parsing.
from pathlib import Path
import re
from bs4 import BeautifulSoup

# Locate the existing legislative source documents.
source_dir = Path("data/active/legislation")

# Examine each HTML document independently.
for path in sorted(source_dir.glob("*.html")):

    print(f"\n{'=' * 70}")
    print(path.name)

    # Parse the HTML document into a navigable tree.
    soup = BeautifulSoup(
        path.read_text(encoding="utf-8"),
        "html.parser"
    )

    # Identify article, annex and recital anchors.
    patterns = {
        "Articles": r"^art_[0-9]+[a-z]*$",
        "Annexes": r"^anx_[ivxlcdm]+$",
        "Recitals": r"^rct_[0-9]+[a-z]*$"
    }

    # Count and display matching structural elements.
    for label, pattern in patterns.items():

        elements = soup.find_all(
            id=re.compile(pattern, re.IGNORECASE)
        )

        print(f"\n{label}: {len(elements)}")

        # Inspect the first three matching elements.
        for element in elements[:3]:
            print(
                element.get("id"),
                element.name,
                element.get("class"),
                element.get_text(" ", strip=True)[:180]
            )