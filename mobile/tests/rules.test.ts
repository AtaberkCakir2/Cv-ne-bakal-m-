// Saf mantığın birim testleri: Node'un kendi test koşucusu, ek paket yok (`npm test`, Node ≥ 22.18).
// Web ile "aynı olmalı" denen kurallar (iyelik eki, onay sürümü, şifre sınırları) web'in dosyasıyla karşılaştırılır.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { describe, test } from "node:test";
import { fileURLToPath } from "node:url";

import { confirmError, emailError, hasErrors, PASSWORD_MAX, PASSWORD_MIN, passwordError } from "../src/auth/validation.ts";
import { cvFileError, formatElapsed, formatSize, formatWait, MAX_CV_BYTES } from "../src/analysis/cvRules.ts";
import { demandText, isWebUrl, percentOf } from "../src/analysis/format.ts";
import { percentOf as webPercentOf } from "../../web/src/analysis/format.ts";

const HERE = dirname(fileURLToPath(import.meta.url));
const read = (path: string): string => readFileSync(join(HERE, path), "utf-8");

describe("form kuralları", () => {
  test("e-posta", () => {
    assert.equal(emailError("  "), "E-posta adresini girin.");
    assert.match(emailError("ad@ornek") ?? "", /Geçerli/);
    assert.equal(emailError(" ad@ornek.com "), undefined);
  });

  test("şifre sınırları", () => {
    assert.equal(passwordError(""), "Şifreni girin.");
    assert.match(passwordError("a".repeat(PASSWORD_MIN - 1)) ?? "", /en az 8/);
    assert.equal(passwordError("a".repeat(PASSWORD_MIN)), undefined);
    assert.equal(passwordError("a".repeat(PASSWORD_MAX)), undefined);
    assert.match(passwordError("a".repeat(PASSWORD_MAX + 1)) ?? "", /en fazla 128/);
  });

  test("şifre tekrarı ve hata özeti", () => {
    assert.equal(confirmError("abcdefgh", ""), "Şifreni tekrar gir.");
    assert.equal(confirmError("abcdefgh", "abcdefgH"), "Şifreler aynı değil.");
    assert.equal(confirmError("abcdefgh", "abcdefgh"), undefined);
    assert.equal(hasErrors({ email: undefined, password: undefined }), false);
    assert.equal(hasErrors({ email: undefined, password: "x" }), true);
  });
});

describe("CV dosyası", () => {
  const pdf = { uri: "file:///cache/cv.pdf", name: "cv.pdf", mimeType: "application/pdf" };

  test("sadece PDF, boş değil, en fazla 5 MB", () => {
    assert.equal(cvFileError({ ...pdf, size: 1000 }), undefined);
    assert.equal(cvFileError({ ...pdf, name: "CV.PDF", mimeType: undefined }), undefined);
    assert.equal(cvFileError({ ...pdf, name: "cv.docx", mimeType: "application/msword" }), "Sadece PDF dosyası yükleyebilirsin.");
    assert.equal(cvFileError({ ...pdf, size: 0 }), "Dosya boş görünüyor.");
    assert.equal(cvFileError({ ...pdf, size: MAX_CV_BYTES }), undefined);
    assert.match(cvFileError({ ...pdf, size: MAX_CV_BYTES + 1 }) ?? "", /en fazla 5 MB/);
  });

  test("boyut ve süre metinleri", () => {
    assert.equal(formatSize(100), "1 KB");
    assert.equal(formatSize(300 * 1024), "300 KB");
    assert.equal(formatSize(5.5 * 1024 * 1024), "5,5 MB");
    assert.equal(formatWait(45.4), "45 saniye");
    assert.equal(formatWait(0), "1 saniye");
    assert.equal(formatWait(2280), "38 dakika");
    assert.equal(formatElapsed(42), "42 sn");
    assert.equal(formatElapsed(125), "2 dk 5 sn");
  });
});

describe("sonuç metinleri", () => {
  test("yüzde iyelik eki", () => {
    const cases: [number, string][] = [
      [0, "%0'ı"], [0.01, "%1'i"], [0.03, "%3'ü"], [0.06, "%6'sı"], [0.09, "%9'u"], [0.1, "%10'u"],
      [0.2, "%20'si"], [0.4, "%40'ı"], [0.6, "%60'ı"], [0.75, "%75'i"], [0.9, "%90'ı"], [1, "%100'ü"],
      [1.5, "%100'ü"], [-1, "%0'ı"], [Number.NaN, "%0'ı"],
    ];
    for (const [ratio, expected] of cases) assert.equal(percentOf(ratio), expected, String(ratio));
  });

  test("yüzde metni web ile aynı (0–100)", () => {
    for (let n = 0; n <= 100; n++) assert.equal(percentOf(n / 100), webPercentOf(n / 100), String(n));
  });

  test("talep metni ve bağlantılar", () => {
    assert.equal(demandText(0.75, 150), "150 ilanın %75'i istiyor");
    assert.equal(demandText(0.75, null), "ilanların %75'i istiyor");
    assert.equal(isWebUrl("https://example.com"), true);
    assert.equal(isWebUrl("HTTP://example.com"), true);
    assert.equal(isWebUrl("javascript:alert(1)"), false);
    assert.equal(isWebUrl("file:///etc/passwd"), false);
  });
});

describe("web ile aynı olması gerekenler", () => {
  const constant = (source: string, name: string) => source.match(new RegExp(`${name} = ([^;]+);`))?.[1];

  test("onay sürümü", () => {
    const mobile = constant(read("../src/auth/consents.ts"), "CONSENT_VERSION");
    assert.ok(mobile);
    assert.equal(constant(read("../../web/src/auth/consents.ts"), "CONSENT_VERSION"), mobile);
  });

  test("şifre sınırları", () => {
    const web = read("../../web/src/auth/validation.ts");
    assert.equal(constant(web, "PASSWORD_MIN"), String(PASSWORD_MIN));
    assert.equal(constant(web, "PASSWORD_MAX"), String(PASSWORD_MAX));
  });
});
