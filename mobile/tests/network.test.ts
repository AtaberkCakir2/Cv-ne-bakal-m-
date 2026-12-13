// Ağ katmanı: zaman aşımı, hata metinleri, CV yükleme gövdesi (Expo'nun kendi dönüştürücüsüyle).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createServer, type Server } from "node:http";
import { createRequire } from "node:module";
import type { AddressInfo } from "node:net";
import { after, before, describe, test } from "node:test";

import { cvForm } from "../src/analysis/uploadForm.ts";
import { fieldErrors, problemMessage, RequestTimeout } from "../src/api/problem.ts";
import { fetchWithTimeout, REQUEST_TIMEOUT_MS, timeoutFor, UPLOAD_TIMEOUT_MS } from "../src/api/timeout.ts";

describe("zaman aşımı", () => {
  let server: Server;
  let base = "";

  before(async () => {
    server = createServer((req, res) => {
      if (req.url === "/ok") res.writeHead(200, { "Content-Type": "application/json", "X-A": "1" }).end('{"ad":"Çağrı"}');
      else if (req.url === "/bos") res.writeHead(204).end();
      else if (req.url === "/yarim") res.writeHead(200).write("{"); // başlık geldi, gövde takıldı
      // diğerleri: hiç yanıt yok
    });
    await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });

  after(() => {
    server.closeAllConnections();
    server.close();
  });

  test("susan sunucu ve yarım kalan gövde RequestTimeout verir", async () => {
    await assert.rejects(fetchWithTimeout(new Request(`${base}/sus`), 50), RequestTimeout);
    await assert.rejects(fetchWithTimeout(new Request(`${base}/yarim`), 200), RequestTimeout);
  });

  test("yanıt olduğu gibi döner", async () => {
    const res = await fetchWithTimeout(new Request(`${base}/ok`), 5000);
    assert.equal(res.status, 200);
    assert.equal(res.headers.get("X-A"), "1");
    assert.deepEqual(await res.json(), { ad: "Çağrı" });
    assert.equal((await fetchWithTimeout(new Request(`${base}/bos`), 5000)).status, 204);
  });

  test("çağıranın iptali zaman aşımı sayılmaz", async () => {
    const abort = new AbortController();
    const pending = fetchWithTimeout(new Request(`${base}/sus`, { signal: abort.signal }), 5000);
    setTimeout(() => abort.abort(), 20);
    await assert.rejects(pending, (e: Error) => !(e instanceof RequestTimeout) && e.name === "AbortError");
  });

  test("sadece CV yüklemesi uzun süre alır", () => {
    const url = "http://x/api/v1/analyses";
    assert.equal(timeoutFor(new Request(url, { method: "POST" })), UPLOAD_TIMEOUT_MS);
    assert.equal(timeoutFor(new Request(`${url}?limit=20`)), REQUEST_TIMEOUT_MS);
    assert.equal(timeoutFor(new Request(`${url}/1/feedback`, { method: "POST" })), REQUEST_TIMEOUT_MS);
  });
});

describe("hata metinleri", () => {
  test("bağlantı ve zaman aşımı", () => {
    assert.match(problemMessage(new RequestTimeout()), /yanıt vermedi/);
    assert.match(problemMessage(new TypeError("Network request failed")), /ulaşılamadı/);
    assert.match(problemMessage(new Error("fetch failed: Unable to resolve host")), /ulaşılamadı/); // Expo FetchError
  });

  test("backend hatası", () => {
    assert.equal(problemMessage({ title: "Hata", detail: "Ayrıntı" }), "Ayrıntı");
    assert.equal(problemMessage({ title: "Hata", request_id: "0123456789ab" }), "Hata (Hata kodu: 01234567)");
    for (const e of [undefined, null, {}]) assert.equal(problemMessage(e), "Beklenmeyen bir hata oluştu.");
    assert.deepEqual(Object.keys(fieldErrors({ errors: [{ field: "email", message: "x" }, { field: "a.b", message: "y" }] })), ["email", "a"]);
    assert.deepEqual(fieldErrors(undefined), {});
  });
});

describe("CV yükleme gövdesi", () => {
  type Convert = (form: FormData, boundary: string) => Promise<{ body: Uint8Array }>;

  /** Expo'nun uygulamada çalışan dönüştürücüsü (paket sürümü değişirse test onu sınar). */
  function expoConverter(): Convert {
    const require = createRequire(import.meta.url);
    const ts = require("typescript") as typeof import("typescript");
    const source = readFileSync(require.resolve("expo/src/winter/fetch/convertFormData.ts"), "utf-8");
    const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } });
    const exports: { convertFormDataAsync?: Convert } = {};
    new Function("exports", "require", outputText)(exports, () => ({}));
    assert.ok(exports.convertFormDataAsync);
    return exports.convertFormDataAsync;
  }

  /** React Native'in FormData'sı: değeri çevirmeden saklar (Node'unki nesneyi metne çevirirdi). */
  class NativeFormData {
    parts: [string, unknown][] = [];
    append(name: string, value: unknown) {
      this.parts.push([name, value]);
    }
    entries() {
      return this.parts.values();
    }
  }

  const original = globalThis.FormData;
  before(() => {
    globalThis.FormData = NativeFormData as unknown as typeof FormData;
  });
  after(() => {
    globalThis.FormData = original;
  });

  test("Expo dosyayı ve pozisyonu gönderir", async () => {
    const pdf = new TextEncoder().encode("%PDF-1.7 deneme");
    const { body } = await expoConverter()(cvForm("özgeçmiş.pdf", 3, async () => pdf), "S");
    const text = new TextDecoder().decode(body);
    assert.match(text, /name="file"; filename="[^"]+\.pdf"\r\ncontent-type: application\/pdf\r\n\r\n%PDF-1\.7 deneme\r\n/);
    assert.match(text, /name="target_role_id"\r\n\r\n3\r\n/);
  });

  test("eski {uri} parçası Expo'da gönderilemiyor", async () => {
    const form = new FormData();
    form.append("file", { uri: "file:///cv.pdf", name: "cv.pdf", type: "application/pdf" } as unknown as Blob);
    await assert.rejects(expoConverter()(form, "S"), /Unsupported FormDataPart/);
  });
});
