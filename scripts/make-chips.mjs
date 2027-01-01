// Draws the README's pixel-lettered title and tool chips into assets/.
// To add a tool: add a line to CHIPS, then from the repo root run
//   npm i --no-save simple-icons opentype.js wawoff2 @fontsource/departure-mono
//   node scripts/make-chips.mjs
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(path.join(process.env.CHIP_MODULES ?? process.cwd(), 'x.js'));
const opentype = require('opentype.js');
const wawoff2 = require('wawoff2');

const modules = path.join(process.env.CHIP_MODULES ?? process.cwd(), 'node_modules');
const woff2 = fs.readFileSync(`${modules}/@fontsource/departure-mono/files/departure-mono-latin-400-normal.woff2`);
const ttf = Buffer.from(await wawoff2.decompress(woff2));
const font = opentype.parse(ttf.buffer.slice(ttf.byteOffset, ttf.byteOffset + ttf.length));

const THEMES = {
  dark: { fill: '#121d1f', edge: '#2c4546', text: '#d9ebe4' },
  light: { fill: '#f1f7f4', edge: '#b9d0c8', text: '#16302b' },
};

// slug: [label, icon colour on dark, icon colour on light]. No colour = same as the label.
const CHIPS = {
  python: ['Python', '#5b9fd6', '#3776ab'],
  cplusplus: ['C++', '#5c9bd6', '#00599c'],
  c: ['C', '#a8b9cc', '#5d7288'],
  rust: ['Rust'],
  go: ['Go', '#00add8', '#0089ab'],
  r: ['R', '#5c94e0', '#276dc3'],
  javascript: ['JavaScript', '#f7df1e', '#a88f00'],
  typescript: ['TypeScript', '#4b91dc', '#3178c6'],
  gnubash: ['Bash', '#4eaa25', '#3b861b'],
  scikitlearn: ['scikit-learn', '#f7931e', '#d47506'],
  pandas: ['pandas', '#e8559f', '#150458'],
  numpy: ['NumPy', '#4dabcf', '#1f7fa6'],
  langgraph: ['LangGraph', '#7fc8ff', '#1c3c3c'],
  ollama: ['Ollama'],
  vllm: ['vLLM', '#4ba3ff', '#1c76d6'],
  modelcontextprotocol: ['MCP'],
  fastapi: ['FastAPI', '#12b5a2', '#00897b'],
  tokio: ['Tokio'],
  apachekafka: ['Kafka'],
  redis: ['Redis', '#ff5a4d', '#d82c20'],
  postgresql: ['PostgreSQL', '#6f9ce8', '#4169e1'],
  docker: ['Docker', '#2496ed', '#1a7fcc'],
  kubernetes: ['Kubernetes', '#6a95f5', '#326ce5'],
  git: ['Git', '#f05032', '#d93f22'],
  linux: ['Linux', '#fcc624', '#9a7400'],
  burpsuite: ['Burp Suite', '#ff6633', '#e04e1d'],
  wireshark: ['Wireshark', '#4aa3d0', '#1679a7'],
  linkedin: ['LinkedIn', '#4a9be8', '#0a66c2'],
  gmail: ['Email', '#f2685c', '#d33a2c'],
};

// simple-icons no longer ships LinkedIn.
const LINKEDIN = 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z';
const iconPath = (slug) => slug === 'linkedin'
  ? LINKEDIN
  : fs.readFileSync(`${modules}/simple-icons/icons/${slug}.svg`, 'utf8').match(/ d="([^"]+)"/)[1];

// Rectangle with corners cut in two 2px steps, like the banner's pixel art.
const pixelBox = (w, h, i) => {
  const [l, t, r, b] = [i, i, w - i, h - i];
  return `M${l + 4} ${t}H${r - 4}v2h2v2h2V${b - 4}h-2v2h-2v2H${l + 4}v-2h-2v-2h-2V${t + 4}h2v-2h2z`;
};

const H = 34, ICON = 16, SIZE = 13.75;

fs.mkdirSync('assets/chips', { recursive: true });
for (const [slug, [label, onDark, onLight]] of Object.entries(CHIPS)) {
  const textX = 12 + ICON + 9;
  const w = Math.ceil(textX + font.getAdvanceWidth(label, SIZE) + 12);
  const text = font.getPath(label, textX, 22, SIZE).toPathData(2);
  for (const [theme, c] of Object.entries(THEMES)) {
    const icon = (theme === 'dark' ? onDark : onLight) ?? c.text;
    fs.writeFileSync(`assets/chips/${slug}-${theme}.svg`,
      `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${H}" viewBox="0 0 ${w} ${H}" role="img" aria-label="${label}">`
      + `<path fill="${c.edge}" d="${pixelBox(w, H, 0)}"/><path fill="${c.fill}" d="${pixelBox(w, H, 1.5)}"/>`
      + `<path fill="${icon}" transform="translate(12 9) scale(${+(ICON / 24).toFixed(4)})" d="${iconPath(slug)}"/>`
      + `<path fill="${c.text}" d="${text}"/></svg>\n`);
  }
}

const title = "Hey, I'm Rajatjyoti Biswas";
const split = "Hey, I'm ";
const big = 33;
const lead = font.getAdvanceWidth(split, big);
const tw = Math.ceil(font.getAdvanceWidth(title, big));
for (const [theme, [soft, strong]] of Object.entries({ dark: ['#8fa9a2', '#a5ecd0'], light: ['#5c736c', '#0d6b52'] })) {
  fs.writeFileSync(`assets/title-${theme}.svg`,
    `<svg xmlns="http://www.w3.org/2000/svg" width="${tw}" height="44" viewBox="0 0 ${tw} 44" role="img" aria-label="${title}">`
    + `<path fill="${soft}" d="${font.getPath(split, 0, 33, big).toPathData(1)}"/>`
    + `<path fill="${strong}" d="${font.getPath(title.slice(split.length), lead, 33, big).toPathData(1)}"/></svg>\n`);
}
