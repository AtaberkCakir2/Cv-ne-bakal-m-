// Logo (infra/landing/favicon.svg) ve kaynak/*.svg'den uygulama simgesi PNG'lerini üretir. Ayrıntı: infra/marka/README.md
// Çalıştırma (repo kökünde, tests/e2e'de `npm ci` ve `npx playwright install chromium` yapılmış olmalı):
//   node infra/marka/uret.mjs
import { createRequire } from "node:module";
import { readFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const burasi = dirname(fileURLToPath(import.meta.url));
const kok = join(burasi, "..", "..");
const { chromium } = createRequire(join(kok, "tests", "e2e", "package.json"))("@playwright/test");

const svg = (yol) => readFileSync(join(kok, yol), "utf8");
const logo = svg("infra/landing/favicon.svg");
const kare = svg("infra/marka/kaynak/kare.svg");
const onPlan = svg("infra/marka/kaynak/on-plan.svg");
const tekRenk = svg("infra/marka/kaynak/tek-renk.svg");
const TURUNCU = "#cd5830";

// [çıktı, boyut, svg, kenar boşluğu (px), zemin]: zemin yoksa şeffaf
const isler = [
  ["mobil/icon.png", 1024, kare, 0, TURUNCU],
  ["mobil/android-icon-foreground.png", 512, onPlan, 0, null],
  ["mobil/android-icon-background.png", 512, null, 0, TURUNCU],
  ["mobil/android-icon-monochrome.png", 432, tekRenk, 0, null],
  ["mobil/splash-icon.png", 1024, logo, 0, null],
  ["mobil/favicon.png", 48, logo, 0, null],
  ["masaustu/icon.png", 1024, logo, 64, null],
  ["magaza/play-store-512.png", 512, kare, 0, TURUNCU],
];

const tarayici = await chromium.launch();
try {
  for (const [cikti, boyut, icerik, bosluk, zemin] of isler) {
    const sayfa = await tarayici.newPage({ viewport: { width: boyut, height: boyut } });
    const ic = boyut - 2 * bosluk;
    const govde = icerik
      ? icerik.replace("<svg ", `<svg width="${ic}" height="${ic}" style="position:absolute;left:${bosluk}px;top:${bosluk}px" `)
      : "";
    await sayfa.setContent(
      `<!doctype html><html><body style="margin:0;background:${zemin ?? "transparent"}">${govde}</body></html>`,
    );
    const hedef = join(burasi, cikti);
    mkdirSync(dirname(hedef), { recursive: true });
    await sayfa.screenshot({ path: hedef, omitBackground: !zemin });
    await sayfa.close();
    console.log(`${cikti} (${boyut}×${boyut})`);
  }
} finally {
  await tarayici.close();
}
