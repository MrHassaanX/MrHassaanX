import fs from "node:fs";

const file = "assets/glancecard-stars.svg";
const targetRatio = 1.7;
const marker = 'data-stars-height-normalized="true"';

let svg = fs.readFileSync(file, "utf8");
const rootMatch = /<svg\\b[^>]*>/.exec(svg);
if (!rootMatch) throw new Error("Could not find the root SVG element.");

const rootStart = rootMatch.index;
const root = rootMatch[0];
const rootEnd = rootStart + root.length;
const widthMatch = root.match(/\\bwidth="([0-9.]+)"/);
const heightMatch = root.match(/\\bheight="([0-9.]+)"/);
if (!widthMatch || !heightMatch) throw new Error("The stars SVG has no numeric width/height.");

const width = Number(widthMatch[1]);
const originalHeight = Number(heightMatch[1]);
if (!(width > 0 && originalHeight > 0)) throw new Error("Invalid stars SVG dimensions.");

const targetHeight = Number((width / targetRatio).toFixed(4));
if (!svg.includes(marker)) {
  const defsEnd = svg.indexOf("</defs>", rootEnd);
  const svgEnd = svg.lastIndexOf("</svg>");
  if (defsEnd < 0 || svgEnd < defsEnd) {
    throw new Error("Could not safely locate the SVG definitions and artwork.");
  }

  const artworkStart = defsEnd + "</defs>".length;
  const prefix = svg.slice(0, artworkStart);
  const artwork = svg.slice(artworkStart, svgEnd);
  const scaleY = targetHeight / originalHeight;

  svg = prefix
    + '<g ' + marker + ' transform="scale(1 '
    + scaleY.toFixed(8)
    + ')">'
    + artwork
    + "</g>"
    + svg.slice(svgEnd);
}

const updatedRoot = root
  .replace(/\\bheight="[0-9.]+"/, 'height="' + targetHeight + '"')
  .replace(/\\bviewBox="[^"]+"/, 'viewBox="0 0 ' + width + " " + targetHeight + '"');

svg = svg.slice(0, rootStart) + updatedRoot + svg.slice(rootEnd);
fs.writeFileSync(file, svg, "utf8");
console.log("Normalized GitHub stars card to " + width + "x" + targetHeight + " (ratio " + targetRatio + ").");
