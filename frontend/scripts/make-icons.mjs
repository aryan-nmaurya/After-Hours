// Make every app icon and splash image from assets/app-icon.webp. Run from frontend/: node scripts/make-icons.mjs
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chromium } from "playwright";

const RES = "android/app/src/main/res";
const source = `data:image/webp;base64,${readFileSync("assets/app-icon.webp").toString("base64")}`;

const browser = await chromium.launch();
const page = await browser.newPage();
await page.setContent("<canvas></canvas>");
const background = await page.evaluate(async (src) => {
  window.art = new Image();
  window.art.src = src;
  await window.art.decode();
  // The dark violet just inside the artwork's frame, so padding blends into it.
  const c = new OffscreenCanvas(window.art.width, window.art.height).getContext("2d");
  c.drawImage(window.art, 0, 0);
  const [r, g, b] = c.getImageData(Math.round(window.art.width / 2), Math.round(window.art.height * 0.045), 1, 1).data;
  return `#${[r, g, b].map((v) => v.toString(16).padStart(2, "0")).join("")}`;
}, source);

/**
 * scale: artwork width as a share of the shorter side. fill: paint the background first.
 * shape: outline of the whole image. feather: fade the artwork's frame into the background.
 */
async function draw(file, { width, height = width, scale = 1, fill = false, shape = "square", feather = false }) {
  const url = await page.evaluate(
    ({ width, height, scale, fill, shape, feather, background }) => {
      const canvas = document.querySelector("canvas");
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingQuality = "high";
      if (shape !== "square") {
        ctx.beginPath();
        if (shape === "circle") ctx.arc(width / 2, height / 2, width / 2, 0, Math.PI * 2);
        else ctx.roundRect(0, 0, width, height, width * 0.21);
        ctx.clip();
      }
      if (fill) {
        ctx.fillStyle = background;
        ctx.fillRect(0, 0, width, height);
      }
      const size = Math.min(width, height) * scale;
      const layer = new OffscreenCanvas(width, height).getContext("2d");
      layer.imageSmoothingQuality = "high";
      const x = (width - size) / 2;
      const y = (height - size) / 2;
      layer.save();
      layer.beginPath();
      layer.roundRect(x, y, size, size, size * 0.21); // trims the black corners outside the artwork
      layer.clip();
      layer.drawImage(window.art, x - size * 0.008, y - size * 0.008, size * 1.016, size * 1.016);
      layer.restore();
      if (feather) {
        const fade = layer.createRadialGradient(width / 2, height / 2, size * 0.5, width / 2, height / 2, size * 0.66);
        fade.addColorStop(0, "rgba(0,0,0,1)");
        fade.addColorStop(1, "rgba(0,0,0,0)");
        layer.globalCompositeOperation = "destination-in";
        layer.fillStyle = fade;
        layer.fillRect(0, 0, width, height);
      }
      ctx.drawImage(layer.canvas, 0, 0);
      return canvas.toDataURL("image/png");
    },
    { width, height, scale, fill, shape, feather, background },
  );
  writeFileSync(file, Buffer.from(url.split(",")[1], "base64"));
}

// Web: browser tab, iOS home screen, installable app.
mkdirSync("public/icons", { recursive: true });
await draw("app/icon.png", { width: 256, shape: "rounded" });
await draw("app/apple-icon.png", { width: 180, fill: true });
await draw("public/icons/icon-192.png", { width: 192, shape: "rounded" });
await draw("public/icons/icon-512.png", { width: 512, shape: "rounded" });
await draw("public/icons/maskable-512.png", { width: 512, scale: 0.8, fill: true, feather: true });

// Android launcher icons. Adaptive icons show only the middle of the foreground, hence the small scale.
for (const [density, legacy, adaptive] of [["mdpi", 48, 108], ["hdpi", 72, 162], ["xhdpi", 96, 216], ["xxhdpi", 144, 324], ["xxxhdpi", 192, 432]]) {
  const dir = join(RES, `mipmap-${density}`);
  await draw(join(dir, "ic_launcher.png"), { width: legacy, shape: "rounded" });
  await draw(join(dir, "ic_launcher_round.png"), { width: legacy, scale: 0.9, fill: true, shape: "circle", feather: true });
  await draw(join(dir, "ic_launcher_foreground.png"), { width: adaptive, scale: 0.63, feather: true });
}

for (const dir of readdirSync(RES).filter((d) => d.startsWith("drawable"))) {
  const file = join(RES, dir, "splash.png");
  if (!existsSync(file)) continue;
  const png = readFileSync(file);
  await draw(file, { width: png.readUInt32BE(16), height: png.readUInt32BE(20), scale: 0.6, fill: true, feather: true });
}

writeFileSync(
  join(RES, "values", "ic_launcher_background.xml"),
  `<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">${background}</color>
</resources>
`,
);
await browser.close();
console.log("icons written; background", background);
