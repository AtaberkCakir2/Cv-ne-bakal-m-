import { RequestTimeout } from "./problem.ts";

/**
 * React Native'in fetch'inde varsayılan zaman aşımı yok: bağlantı kopmadan susan sunucuda (kapsama alanı dışı, uyuyan
 * Wi-Fi) ekran sonsuza dek "yükleniyor" kalırdı. Yenileme isteği de takılırsa onu bekleyen bütün istekler takılırdı.
 */
export const REQUEST_TIMEOUT_MS = 30_000;
/** 5 MB'lık CV yavaş mobil bağlantıda da bu sürede gider. */
export const UPLOAD_TIMEOUT_MS = 90_000;

export function timeoutFor(request: Request): number {
  const upload = request.method === "POST" && new URL(request.url).pathname === "/api/v1/analyses";
  return upload ? UPLOAD_TIMEOUT_MS : REQUEST_TIMEOUT_MS;
}

/**
 * Süresi dolunca isteği iptal edip `RequestTimeout` fırlatan fetch. Çağıranın kendi iptal sinyali de geçerli kalır.
 * Süre gövdenin okunmasını da kapsar (başlıklar gelip gövde takılabilir). API yanıtları hep metin (JSON) olduğu için
 * gövde metin olarak okunur.
 */
export async function fetchWithTimeout(request: Request, ms: number = timeoutFor(request)): Promise<Response> {
  const abort = new AbortController();
  const outer = request.signal;
  const forward = () => abort.abort();
  if (outer?.aborted) forward();
  outer?.addEventListener("abort", forward);
  let expired = false;
  const timer = setTimeout(() => {
    expired = true;
    abort.abort();
  }, ms);
  try {
    const response = await fetch(request, { signal: abort.signal });
    const { status, statusText, headers } = response;
    const text = await response.text();
    return new Response(text || null, { status, statusText, headers });
  } catch (error) {
    throw expired ? new RequestTimeout() : error;
  } finally {
    clearTimeout(timer);
    outer?.removeEventListener("abort", forward);
  }
}
