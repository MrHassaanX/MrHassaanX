const username = "MrHassaanX";
const token = process.env.GITHUB_TOKEN;
const headers = {
  Accept: "application/vnd.github+json",
  "X-GitHub-Api-Version": "2022-11-28",
  "User-Agent": "profile-language-card"
};
if (token) headers.Authorization = "Bearer " + token;

async function getJson(url) {
  const response = await fetch(url, { headers });
  if (!response.ok) throw new Error("GitHub API " + response.status + " for " + url);
  return response.json();
}

const repos = [];
for (let page = 1; page <= 10; page += 1) {
  const batch = await getJson("https://api.github.com/users/" + username + "/repos?type=owner&per_page=100&page=" + page);
  repos.push(...batch);
  if (batch.length < 100) break;
}
const included = repos.filter(repo => repo.visibility === "public" && !repo.fork && !repo.archived && repo.name !== username);
const totals = new Map();
let cursor = 0;
const workers = Array.from({ length: Math.min(6, included.length) }, async () => {
  while (cursor < included.length) {
    const repo = included[cursor++];
    const languages = await getJson(repo.languages_url);
    for (const [name, bytes] of Object.entries(languages)) totals.set(name, (totals.get(name) || 0) + bytes);
  }
});
await Promise.all(workers);

const palette = {
  Java: "#2AA5E0", Python: "#19C9B5", PHP: "#2FBF71", HTML: "#e34c26",
  CSS: "#663399", JavaScript: "#f1e05a", TypeScript: "#3178c6", Dockerfile: "#384d54",
  Shell: "#89e051", C: "#555555", "C++": "#f34b7d", Go: "#00ADD8",
  Kotlin: "#A97BFF", Rust: "#dea584", Ruby: "#701516", YAML: "#cb171e"
};
const languages = [...totals.entries()].sort((a, b) => b[1] - a[1]).slice(0, 10);
const total = languages.reduce((sum, [, bytes]) => sum + bytes, 0);
const esc = value => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&apos;");
const barX = 26, barWidth = 508;
let currentX = barX;
const segments = languages.map(([name, bytes], i) => {
  const width = i === languages.length - 1 ? barX + barWidth - currentX : Math.round(bytes / total * barWidth);
  const segment = '<rect x="' + currentX + '" y="65" width="' + Math.max(width, 0) + '" height="14" fill="' + (palette[name] || "#8b949e") + '"/>';
  currentX += width;
  return segment;
}).join("");
const rows = languages.map(([name, bytes], i) => {
  const col = i < 5 ? 0 : 1, row = i % 5, x = col === 0 ? 28 : 292, y = 111 + row * 21;
  const pct = total ? (bytes / total * 100).toFixed(1).replace(/\.0$/, "") : "0";
  const color = palette[name] || "#8b949e";
  return '<circle cx="' + (x + 5) + '" cy="' + (y - 4) + '" r="4" fill="' + color + '"/><text x="' + (x + 16) + '" y="' + y + '" fill="#e8f1f2" font-family="Arial,sans-serif" font-size="13">' + esc(name) + '</text><text x="' + (x + 236) + '" y="' + y + '" text-anchor="end" fill="#9bb3be" font-family="Arial,sans-serif" font-size="12">' + pct + '%</text>';
}).join("");
const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="560" height="230" viewBox="0 0 560 230" role="img" aria-labelledby="title desc">' +
  '<title id="title">Top programming languages</title><desc id="desc">Language usage across public, non-fork repositories, ranked by code size.</desc>' +
  '<rect x="1" y="1" width="558" height="228" rx="10" fill="#0C141A" stroke="#1E2B33"/>' +
  '<path d="M14 14h13M14 14v13M546 14h-13M546 14v13" stroke="#19C9B5" stroke-width="1.5"/>' +
  '<text x="28" y="35" fill="#9BB3BE" font-family="Consolas,monospace" font-size="12" letter-spacing="3">[ TOP LANGUAGES ]</text>' +
  '<text x="532" y="35" text-anchor="end" fill="#55717a" font-family="Consolas,monospace" font-size="9" letter-spacing="1">PUBLIC REPOS / EN</text>' +
  '<rect x="' + barX + '" y="65" width="' + barWidth + '" height="14" rx="7" fill="#1E2B33"/>' +
  '<clipPath id="clip"><rect x="' + barX + '" y="65" width="' + barWidth + '" height="14" rx="7"/></clipPath><g clip-path="url(#clip)">' + segments + '</g>' +
  (languages.length ? rows : '<text x="28" y="115" fill="#e8f1f2" font-family="Arial,sans-serif" font-size="13">No public language data found.</text>') +
  '<text x="28" y="214" fill="#55717a" font-family="Consolas,monospace" font-size="9" letter-spacing="1">BASED ON REPOSITORY CODE SIZE · UPDATED DAILY</text></svg>';
const fs = await import("node:fs/promises");
await fs.mkdir("assets", { recursive: true });
await fs.writeFile("assets/top-languages.svg", svg, "utf8");

const glancecard = await fs.readFile("glancecard/profile-dark.svg", "utf8");
const labelMarker = 'class="label disp">Stars</text>';
const labelAt = glancecard.indexOf(labelMarker);
const valueMarker = 'class="value disp">';
const valueAt = glancecard.lastIndexOf(valueMarker, labelAt);
const valueStart = valueAt + valueMarker.length;
const valueEnd = glancecard.indexOf("</text>", valueStart);
if (labelAt < 0 || valueAt < 0 || valueEnd < 0) throw new Error("Could not find Glancecard's public star total.");
const starCount = esc(glancecard.slice(valueStart, valueEnd).trim());
const starsSvg = '<svg xmlns="http://www.w3.org/2000/svg" width="560" height="144" viewBox="0 0 560 144" role="img" aria-labelledby="title desc">' +
  '<title id="title">GitHub stars</title><desc id="desc">' + starCount + ' stars across public repositories.</desc>' +
  '<defs><linearGradient id="g"><stop stop-color="#2AA5E0"/><stop offset=".52" stop-color="#19C9B5"/><stop offset="1" stop-color="#2FBF71"/></linearGradient><radialGradient id="glow"><stop stop-color="#143f47"/><stop offset="1" stop-color="#0C141A"/></radialGradient></defs>' +
  '<rect x="1" y="1" width="558" height="142" rx="18" fill="url(#glow)" stroke="#1E2B33" stroke-width="2"/>' +
  '<path d="M20 22h14M20 22v14M540 22h-14M540 22v14" stroke="url(#g)" stroke-width="2"/>' +
  '<path d="m75 45 7 14 15 2-11 10 3 15-14-7-13 7 3-15-11-10 15-2z" fill="none" stroke="url(#g)" stroke-width="3" stroke-linejoin="round"/>' +
  '<text x="124" y="58" fill="#9BB3BE" font-family="Consolas,monospace" font-size="12" letter-spacing="3">GITHUB STARS</text>' +
  '<text x="124" y="105" fill="#E8F1F2" font-family="Arial,sans-serif" font-size="42" font-weight="750">' + starCount + '</text>' +
  '<text x="166" y="103" fill="#9BB3BE" font-family="Arial,sans-serif" font-size="15">across public repositories</text>' +
  '<text x="540" y="124" text-anchor="end" fill="#55717a" font-family="Consolas,monospace" font-size="9" letter-spacing="1">GLANCECARD · UPDATED DAILY</text></svg>';
await fs.writeFile("assets/glancecard-stars.svg", starsSvg, "utf8");
