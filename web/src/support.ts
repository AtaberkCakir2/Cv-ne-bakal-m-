// Hata bildirme kanalı: GitHub Issues (karar #48; Go-Live #47, beta/UAT planı T-078).
// Alan adında e-posta yok; repo herkese açık olduğu için bildirimler de herkese açıktır.
export const ISSUES_URL = "https://github.com/AtaberkCakir2/Cv-ne-bakal-m-/issues";

/**
 * Önceden doldurulmuş "yeni issue" bağlantısı. Sayfa yolu eklenir, sorgu dizesi eklenmez
 * (bağlantı token'ları orada olabilir). Kayıt herkese açık olduğu için CV ve kişisel bilgi istenmez.
 */
export function bugReportHref(path: string): string {
  const title = "Hata bildirimi";
  const body = [
    "> Bu sayfa herkese açıktır. CV'nizi, şifrenizi, e-posta adresinizi veya başka kişisel bilgilerinizi yazmayın.",
    "",
    "**Ne yapıyordunuz?**",
    "",
    "**Ne olmasını bekliyordunuz, ne oldu?**",
    "",
    "**Hata kodu (ekranda görünüyorsa):**",
    "",
    `Sayfa: ${path}`,
    `Tarayıcı: ${navigator.userAgent}`,
  ].join("\n");
  return `${ISSUES_URL}/new?title=${encodeURIComponent(title)}&body=${encodeURIComponent(body)}`;
}
