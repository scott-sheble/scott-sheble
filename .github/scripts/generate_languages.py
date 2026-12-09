import os
import html
import requests
from collections import defaultdict
from pathlib import Path

TOKEN = os.environ["GITHUB_TOKEN"]
USERNAME = "scott-sheble"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json"
}

# Retrieve all accessible repositories owned by you.
repos = []
page = 1

while True:
    response = requests.get(
        "https://api.github.com/user/repos",
        headers=HEADERS,
        params={
            "per_page": 100,
            "page": page,
            "affiliation": "owner"
        },
        timeout=30
    )

    response.raise_for_status()
    batch = response.json()

    if not batch:
        break

    repos.extend(batch)
    page += 1

# Calculate total source code bytes per language.
languages = defaultdict(int)

for repo in repos:
    if repo["fork"]:
        continue

    response = requests.get(
        repo["languages_url"],
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    for language, size in response.json().items():
        languages[language] += size

# Sort languages from most to least used.
languages = sorted(
    languages.items(),
    key=lambda item: item[1],
    reverse=True
)

total = sum(size for _, size in languages)

# Tokyo Night color palette.
background = "#1a1b26"
foreground = "#a9b1d6"
title = "#7aa2f7"

colors = {
    "Python": "#3572A5",
    "Swift": "#F05138",
    "Rust": "#DEA584",
    "C": "#555555",
    "C++": "#F34B7D",
    "C#": "#178600",
    "Go": "#00ADD8",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "Java": "#B07219",
    "Kotlin": "#A97BFF",
    "HTML": "#E34C26",
    "CSS": "#663399",
    "PHP": "#4F5D95",
    "Shell": "#89E051",
    "Assembly": "#6E4C13",
    "COBOL": "#9CA2DB",
    "SQL": "#E38C00",
    "TeX": "#3D6117",
    "Dockerfile": "#384D54"
}

width = 700
height = 95 + len(languages) * 30

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{width}" height="{height}" '
    f'viewBox="0 0 {width} {height}">',

    f'<rect width="100%" height="100%" '
    f'rx="8" fill="{background}"/>',

    f'<text x="25" y="35" fill="{title}" '
    f'font-size="21" font-family="Arial">'
    f'Programming Languages</text>'
]

# Generate the stacked language distribution bar.
x = 25
bar_width = 650

for language, size in languages:
    segment = (size / total) * bar_width
    color = colors.get(language, "#BB9AF7")

    svg.append(
        f'<rect x="{x:.2f}" y="52" '
        f'width="{segment:.2f}" height="12" '
        f'fill="{color}"/>'
    )

    x += segment

# Generate an individual bar for every language.
for index, (language, size) in enumerate(languages):
    percentage = size / total * 100
    color = colors.get(language, "#BB9AF7")
    y = 90 + index * 30
    label = html.escape(language)

    svg.append(
        f'<circle cx="30" cy="{y - 5}" '
        f'r="5" fill="{color}"/>'

        f'<text x="45" y="{y}" '
        f'fill="{foreground}" font-size="13" '
        f'font-family="Arial">{label}</text>'

        f'<rect x="180" y="{y - 11}" '
        f'width="420" height="8" rx="4" '
        f'fill="#292e42"/>'

        f'<rect x="180" y="{y - 11}" '
        f'width="{percentage * 4.2:.2f}" '
        f'height="8" rx="4" fill="{color}"/>'

        f'<text x="675" y="{y}" '
        f'text-anchor="end" fill="{foreground}" '
        f'font-size="13" font-family="Arial">'
        f'{percentage:.2f}%</text>'
    )

svg.append("</svg>")

# Save the generated SVG.
output = Path("profile-summary-card-output/tokyonight")
output.mkdir(parents=True, exist_ok=True)

(output / "all-languages.svg").write_text(
    "\n".join(svg),
    encoding="utf-8"
)

print(f"Generated statistics for {len(languages)} languages.")