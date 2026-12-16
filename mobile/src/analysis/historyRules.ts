/**
 * Geçmiş listesine sonraki sayfayı ekler. Sayfalar arasında yeni analiz başlatıldıysa kayıtlar bir kayar ve aynı analiz
 * iki sayfada da gelir; ikinci kez eklenmez.
 */
export function appendPage<T extends { analysis_id: string }>(old: readonly T[], page: readonly T[]): T[] {
  const seen = new Set(old.map((a) => a.analysis_id));
  return [...old, ...page.filter((a) => !seen.has(a.analysis_id))];
}
