/* Draws the link preview image and the icons in public/brand/ (and public/favicon.ico) from tokens.css.

     node scripts/brand-images.js

   Run it after changing a colour, the font, the portrait or the line on the card, then rebuild the pages (README.md):
   their preview links carry the image's content hash. Needs Playwright with Chromium. */
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const PUBLIC = path.join(__dirname, '..', 'public'), brand = (f) => path.join(PUBLIC, 'brand', f);
const tokens = fs.readFileSync(brand('tokens.css'), 'utf8'), photo = fs.readFileSync(brand('siddharth.jpg')).toString('base64');
const FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:wght@400..800&display=swap">';

const preview = `<!doctype html>${FONT}<style>${tokens}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;padding:56px;background:var(--bg);color:var(--ink);font-family:var(--body)}
div{height:100%;display:grid;grid-template-columns:330px 1fr;gap:60px;align-items:center;padding:0 64px;border-radius:40px;background:var(--surf);box-shadow:0 2px 4px rgba(14,20,32,.06),0 24px 60px rgba(14,20,32,.1)}
img{width:330px;border-radius:32px;display:block}h1{font-size:88px;font-weight:var(--head);line-height:.98;letter-spacing:-.04em}
p{margin-top:24px;font-size:35px;font-weight:500;line-height:1.28;text-wrap:balance}b{display:block;margin-top:28px;font-size:27px;font-weight:600;color:var(--accent)}
</style><div><img src="data:image/jpeg;base64,${photo}" alt=""><section><h1>Siddharth Shah</h1><p>I build products and the partnerships that make them pay.</p><b>siddharthshah.me</b></section></div>`;

/* the homepage's clock at ten o'clock, in the button's colours; square for phones, which round it themselves */
const icon = (size, square) => `<!doctype html><style>${tokens}*{margin:0}svg{display:block}</style><svg width="${size}" height="${size}" viewBox="0 0 32 32">
${square ? '<rect width="32" height="32" fill="var(--btn)"/>' : '<circle cx="16" cy="16" r="16" fill="var(--btn)"/>'}
<g fill="none" stroke="var(--on-btn)" stroke-linecap="round" ${square ? 'transform="translate(3.2 3.2) scale(.8)"' : ''}><circle cx="16" cy="16" r="11.5" stroke-width="2.4"/><path d="M16 9.4V16L11 13.1" stroke-width="3" stroke-linejoin="round"/></g></svg>`;

(async () => {
  const browser = await chromium.launch();
  const shoot = async (html, width, height) => {
    const page = await browser.newPage({ viewport: { width, height } });
    await page.setContent(html, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const png = await page.screenshot({ omitBackground: true });
    await page.close();
    return png;
  };
  fs.writeFileSync(brand('og.png'), await shoot(preview, 1200, 630));
  fs.writeFileSync(brand('apple-touch-icon.png'), await shoot(icon(180, true), 180, 180));
  fs.writeFileSync(brand('icon-192.png'), await shoot(icon(192, true), 192, 192));
  fs.writeFileSync(brand('favicon-32.png'), await shoot(icon(32), 32, 32));
  /* an .ico file is a 22-byte header around one PNG */
  const png = await shoot(icon(48), 48, 48), head = Buffer.alloc(22);
  head.writeUInt16LE(1, 2); head.writeUInt16LE(1, 4); head[6] = 48; head[7] = 48;
  head.writeUInt16LE(1, 10); head.writeUInt16LE(32, 12); head.writeUInt32LE(png.length, 14); head.writeUInt32LE(22, 18);
  fs.writeFileSync(path.join(PUBLIC, 'favicon.ico'), Buffer.concat([head, png]));
  await browser.close();
})();
