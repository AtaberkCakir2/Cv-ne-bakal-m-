// Sürüm notundaki ve indirme sayfasındaki "İndirme" tablosunu SHA256SUMS dosyalarından üretir (T-089, T-092).
// desktop.yml her platform için ayrı bir SHA256SUMS üretir (Actions "Artifacts"); ikisi birlikte verilir:
//   node sha-tablosu.cjs windows/SHA256SUMS macos/SHA256SUMS --cikti tablo.md
// (--cikti dosyayı UTF-8 yazar; Windows PowerShell 5.1'de "> tablo.md" UTF-16 yazıp Türkçe harfleri bozar.)
// Dosyalardaki sürüm package.json'daki sürümle aynı olmalı: sürüm yükseltilmeden alınan Artifacts reddedilir.
// Release'e yüklenecek dosyalar da aynı Artifacts'tan alınır; yerelde release:* ile yeniden derlenen dosyaların
// özeti farklı olur.
// Sadece kullanıcının indireceği dosyalar (.exe, .dmg) tabloya girer; .zip ve .blockmap otomatik güncelleme içindir.
// Bağlantılar karar #36'daki sürüm reposunun (cvnebakalim-surumler) "releases/download/v<sürüm>/" adresine gider;
// adres Release yayımlandıktan sonra açılır.
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const DEPO = "https://github.com/AtaberkCakir2/cvnebakalim-surumler";

// package.json build.win.artifactName ve build.mac.artifactName ile aynı kalıplar.
const KALIPLAR = [
  { re: /^CvneBakalim-Setup-(.+)\.exe$/, platform: "Windows 10/11", sira: 0 },
  { re: /^CvneBakalim-(.+)-arm64\.dmg$/, platform: "macOS (Apple Silicon: M1 ve sonrası)", sira: 1 },
  { re: /^CvneBakalim-(.+)-x64\.dmg$/, platform: "macOS (Intel)", sira: 2 },
];

/** "özet  dosya" ya da "özet *dosya" satırlarını (sha256sum / shasum -a 256) okur. */
function satirlariOku(metin) {
  const sonuc = [];
  for (const satir of metin.split(/\r?\n/)) {
    if (!satir.trim()) continue;
    const m = /^([0-9a-fA-F]{64}) [ *](.+)$/.exec(satir.trim());
    if (!m) throw new Error(`SHA256SUMS satırı okunamadı: ${satir}`);
    sonuc.push({ ozet: m[1].toLowerCase(), dosya: m[2].trim() });
  }
  return sonuc;
}

/** Satırlardan markdown tablosu; tek bir sürüm olmalı ve her platform en çok bir kez geçmeli. */
function tablo(satirlar, beklenenSurum) {
  const bulunan = [];
  for (const { ozet, dosya } of satirlar) {
    const k = KALIPLAR.find((x) => x.re.test(dosya));
    if (!k) continue;
    if (bulunan.some((b) => b.platform === k.platform)) throw new Error(`${k.platform} için birden çok dosya var`);
    bulunan.push({ ...k, surum: k.re.exec(dosya)[1], ozet, dosya });
  }
  if (bulunan.length === 0) throw new Error("Kurulum dosyası (.exe / .dmg) bulunamadı");
  const surumler = [...new Set(bulunan.map((b) => b.surum))];
  if (surumler.length !== 1) throw new Error(`Dosyalarda farklı sürümler var: ${surumler.join(", ")}`);
  if (beklenenSurum && surumler[0] !== beklenenSurum) {
    throw new Error(`Dosyaların sürümü ${surumler[0]}, package.json'daki sürüm ${beklenenSurum}`);
  }
  bulunan.sort((a, b) => a.sira - b.sira);
  const eksik = KALIPLAR.filter((k) => !bulunan.some((b) => b.platform === k.platform)).map((k) => k.platform);
  const satirMd = bulunan.map(
    (b) => `| ${b.platform} | [${b.dosya}](${DEPO}/releases/download/v${encodeURIComponent(b.surum)}/${encodeURIComponent(b.dosya)}) | \`${b.ozet}\` |`,
  );
  return { surum: surumler[0], eksik, md: ["| Platform | Dosya | SHA-256 |", "|---|---|---|", ...satirMd].join("\n") };
}

function main(argv) {
  const yollar = [];
  let cikti = null;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--cikti") cikti = argv[++i];
    else yollar.push(argv[i]);
  }
  if (yollar.length === 0 || cikti === undefined) {
    console.error("Kullanım: node sha-tablosu.cjs <SHA256SUMS> [<SHA256SUMS> …] [--cikti tablo.md]");
    return 2;
  }
  const surum = JSON.parse(fs.readFileSync(path.join(__dirname, "package.json"), "utf8")).version;
  const satirlar = yollar.flatMap((y) => satirlariOku(fs.readFileSync(y, "utf8")));
  const sonuc = tablo(satirlar, surum);
  if (sonuc.eksik.length) console.error(`Uyarı: tabloda eksik platform: ${sonuc.eksik.join(", ")}`);
  if (cikti) fs.writeFileSync(cikti, sonuc.md + "\n", "utf8");
  else process.stdout.write(sonuc.md + "\n");
  return 0;
}

module.exports = { satirlariOku, tablo };

if (require.main === module) {
  try {
    process.exitCode = main(process.argv.slice(2));
  } catch (e) {
    console.error(e.message);
    process.exitCode = 1;
  }
}
