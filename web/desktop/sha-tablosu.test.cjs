// node --test sha-tablosu.test.cjs
"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const { satirlariOku, tablo } = require("./sha-tablosu.cjs");

const A = "a".repeat(64);
const B = "B".repeat(64);
const C = "c".repeat(64);

test("Windows ve macOS SHA256SUMS'tan tablo", () => {
  const satirlar = [
    ...satirlariOku(`${A}  CvneBakalim-Setup-1.0.0.exe\n`),
    ...satirlariOku(
      `${B} *CvneBakalim-1.0.0-x64.dmg\r\n${C}  CvneBakalim-1.0.0-arm64.dmg\n${C}  CvneBakalim-1.0.0-arm64.zip\n`,
    ),
  ];
  const s = tablo(satirlar, "1.0.0");
  assert.equal(s.surum, "1.0.0");
  assert.deepEqual(s.eksik, []);
  const satir = s.md.split("\n");
  assert.equal(satir.length, 5); // başlık, ayraç, exe, arm64, x64 (zip yok)
  assert.match(satir[2], /^\| Windows 10\/11 \| \[CvneBakalim-Setup-1\.0\.0\.exe\]\(.+\/releases\/download\/v1\.0\.0\/CvneBakalim-Setup-1\.0\.0\.exe\) \| `a{64}` \|$/);
  assert.match(satir[3], /Apple Silicon/);
  assert.match(satir[4], /Intel.*`b{64}`/); // özet küçük harfe çevrilir
});

test("eksik platform uyarısı", () => {
  const s = tablo(satirlariOku(`${A}  CvneBakalim-Setup-1.0.0-rc.1.exe\n`));
  assert.equal(s.surum, "1.0.0-rc.1");
  assert.equal(s.eksik.length, 2);
});

test("farklı sürümler ve bozuk satır hata verir", () => {
  assert.throws(
    () => tablo(satirlariOku(`${A}  CvneBakalim-Setup-1.0.0.exe\n${B}  CvneBakalim-0.9.1-x64.dmg\n`)),
    /farklı sürümler/,
  );
  assert.throws(() => satirlariOku("xyz  dosya.exe"), /okunamadı/);
  assert.throws(() => tablo(satirlariOku(`${A}  latest.yml\n`)), /bulunamadı/);
});

test("package.json sürümüyle uyuşmazlık ve çift dosya hata verir", () => {
  const satirlar = satirlariOku(`${A}  CvneBakalim-Setup-0.9.1.exe\n`);
  assert.throws(() => tablo(satirlar, "1.0.0"), /package\.json/);
  assert.throws(
    () => tablo(satirlariOku(`${A}  CvneBakalim-Setup-1.0.0.exe\n${B}  CvneBakalim-Setup-1.0.0.exe\n`)),
    /birden çok dosya/,
  );
});
