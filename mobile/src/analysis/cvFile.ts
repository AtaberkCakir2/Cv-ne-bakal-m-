import { File, Paths } from "expo-file-system";

import type { PickedFile } from "./cvRules";

// Saf kurallar (boyut, tür, süre metinleri) Expo'ya bağlı olmadan sınanabilsin diye cvRules.ts'te.
export * from "./cvRules";

/**
 * Seçilen PDF'in uygulama önbelleğindeki kopyasını siler (PR #161 incelemesi, CLAUDE.md kural 5: CV dosyası saklanmaz).
 * expo-document-picker Android'de content:// adresini okuyabilmek için dosyayı önbelleğe kopyalar; kopya yükleme
 * bitince, başka dosya seçilince ve ekrandan çıkınca silinir. Sadece önbellekteki dosyalara dokunur (kullanıcının asıl
 * dosyası silinmez); silinemezse hata yutulur, işletim sistemi önbelleği zaten temizler.
 */
export function discardCvCopy(file: PickedFile | undefined): void {
  if (!file || !file.uri.startsWith(Paths.cache.uri)) return;
  try {
    const copy = new File(file.uri);
    if (copy.exists) copy.delete();
  } catch {
    // silinemedi; önbellek dosyası, OS temizler
  }
}
