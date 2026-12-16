/** Backend'in RFC 7807 hata biçimi (backend/app/core/errors.py). */
export interface Problem {
  type: string;
  title: string;
  status: number;
  detail?: string;
  instance?: string;
  request_id?: string;
  code?: string;
  errors?: { field: string; message: string }[];
}

/** Sunucu süresinde yanıt vermedi (src/api/timeout.ts). */
export class RequestTimeout extends Error {
  constructor() {
    super("İstek zaman aşımına uğradı");
    this.name = "RequestTimeout";
  }
}

/** Standart fetch `TypeError`, Expo'nun fetch'i "fetch failed: …" metinli `Error` fırlatır. */
function isNetworkError(error: unknown): boolean {
  return error instanceof TypeError || (error instanceof Error && error.message.startsWith("fetch failed"));
}

/** Kullanıcıya gösterilecek Türkçe hata metni; request_id destek için eklenir. */
export function problemMessage(error: unknown): string {
  const p = error as Partial<Problem> | undefined;
  if (error instanceof RequestTimeout) return "Sunucu yanıt vermedi. Bağlantını kontrol edip tekrar dene.";
  if (isNetworkError(error)) return "Sunucuya ulaşılamadı. İnternet bağlantını kontrol et.";
  const text = p?.detail ?? p?.title ?? "Beklenmeyen bir hata oluştu.";
  return p?.request_id ? `${text} (Hata kodu: ${p.request_id.slice(0, 8)})` : text;
}

/** 422 yanıtındaki alan hataları → { alan: mesaj } (web/src/api/client.ts ile aynı). */
export function fieldErrors(error: unknown): Record<string, string> {
  const list = (error as Partial<Problem> | undefined)?.errors ?? [];
  return Object.fromEntries(list.map((e) => [e.field.split(".")[0], "Bu alan geçersiz, kontrol edin."]));
}
