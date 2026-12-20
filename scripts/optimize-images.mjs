import sharp from "sharp";
import fs from "node:fs";
import path from "node:path";

const PUBLIC_DIR = path.resolve("public");
const OUT_DIR = path.join(PUBLIC_DIR, "assets", "opt");
fs.mkdirSync(OUT_DIR, { recursive: true });

const productos = JSON.parse(fs.readFileSync("src/data/productos.json", "utf8"));

const productImages = new Set();
for (const p of productos) {
  if (p.imagen) productImages.add(p.imagen.replace(/^\//, ""));
  if (p.imagen_secundaria) productImages.add(p.imagen_secundaria.replace(/^\//, ""));
}

const extraJobs = [
  // Hero (needs 768w for mobile and 1440w for desktop)
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG5.jpg", slug: "hero-img5", widths: [768, 1440], quality: 74 },
  // ValueProps monolith
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG9.jpg", slug: "patrimonio-img9", widths: [480, 800], quality: 74 },
  // CarruselPatrimonio (5 slides)
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG1.jpg", slug: "patrimonio-img1", widths: [480, 720], quality: 74 },
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG10.jpg", slug: "patrimonio-img10", widths: [480, 720], quality: 74 },
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG3.jpg", slug: "patrimonio-img3", widths: [480, 720], quality: 74 },
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG8.jpg", slug: "patrimonio-img8", widths: [480, 720], quality: 74 },
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG7.jpg", slug: "patrimonio-img7", widths: [480, 720], quality: 74 },
  // ConversionFinal small arches
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG2.jpg", slug: "conversion-img2", widths: [320], quality: 74 },
  { src: "assets/legacy/collection/ProdoIMG12.JPG", slug: "conversion-prod12", widths: [320], quality: 74 },
  // Encargos
  { src: "assets/legacy/carousel/Vitral_arreglado/IMG4.jpg", slug: "encargos-img4", widths: [480, 800], quality: 74 },
  { src: "assets/vitralina/vitral-skylight.jpg", slug: "encargos-skylight", widths: [480, 720], quality: 74 },
];

const manifest = {};

function toSlug(relPath) {
  return path.basename(relPath, path.extname(relPath)).toLowerCase().replace(/[^a-z0-9]+/g, "-");
}

async function processImage(relPath, slug, widths, quality = 74) {
  const fullPath = path.join(PUBLIC_DIR, relPath);
  if (!fs.existsSync(fullPath)) {
    console.warn("Missing:", fullPath);
    return;
  }

  const origSize = fs.statSync(fullPath).size;
  const meta = await sharp(fullPath).metadata();
  const variants = {};

  for (const w of widths) {
    const outName = `${slug}-${w}w.webp`;
    const outPath = path.join(OUT_DIR, outName);
    const info = await sharp(fullPath)
      .rotate()
      .resize({ width: w, withoutEnlargement: true })
      .webp({ quality, effort: 6, smartSubsample: true })
      .toFile(outPath);

    variants[w] = {
      url: `/assets/opt/${outName}`,
      width: info.width,
      height: info.height,
      bytes: info.size,
    };
  }

  manifest[`/${relPath}`] = {
    slug,
    origBytes: origSize,
    origWidth: meta.width,
    origHeight: meta.height,
    variants,
  };
}

for (const rel of productImages) {
  await processImage(rel, `prod-${toSlug(rel)}`, [400, 760], 74);
}

for (const job of extraJobs) {
  await processImage(job.src, job.slug, job.widths, job.quality);
}

fs.writeFileSync("src/data/imageManifest.json", JSON.stringify(manifest, null, 2));

let totalOrig = 0;
let total400 = 0;
let totalMax = 0;
console.log("\n=== OPTIMIZATION SUMMARY ===");
for (const [key, val] of Object.entries(manifest)) {
  const ws = Object.keys(val.variants).map(Number).sort((a, b) => a - b);
  const small = val.variants[ws[0]];
  const large = val.variants[ws[ws.length - 1]];
  totalOrig += val.origBytes;
  total400 += small.bytes;
  totalMax += large.bytes;
  const pct = Math.round((1 - small.bytes / val.origBytes) * 100);
  console.log(
    `${key.slice(0, 46).padEnd(46)} | ${(val.origBytes / 1024).toFixed(0).padStart(5)}KB -> small:${(small.bytes / 1024).toFixed(1).padStart(5)}KB / large:${(large.bytes / 1024).toFixed(1).padStart(5)}KB (-${pct}%)`
  );
}
console.log(
  `\nTOTAL: ${(totalOrig / 1024).toFixed(0)} KB -> mobile:${(total400 / 1024).toFixed(0)} KB / desktop:${(totalMax / 1024).toFixed(0)} KB`
);
