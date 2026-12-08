import type { components } from "../api/schema";
import { LEGAL_URL } from "../config";

export type ConsentType = components["schemas"]["ConsentType"];

/**
 * Onaylanan metnin sürümü; backend onayla birlikte saklar (consents.version). docs/yasal/*.md başındaki sürüm
 * satırıyla aynı olmalı (docs/yasal/README.md "Sürümleme"). Metin değişince burası da değişir.
 */
export const CONSENT_VERSION = "2026-12";

/**
 * Kayıt ekranındaki onay kutuları ve okunacak metnin adresi. Açık rıza istenmez: CV analizinin hukuki sebebi
 * sözleşmenin ifası (karar #45). Mobil (mobile/src/auth/consents.ts) aynı olmalı.
 */
export const CONSENTS: { type: ConsentType; label: string; url: string }[] = [
  { type: "kvkk_aydinlatma", label: "KVKK aydınlatma metnini okudum.", url: `${LEGAL_URL}/aydinlatma/` },
  { type: "kullanim_kosullari", label: "Kullanım koşullarını kabul ediyorum.", url: `${LEGAL_URL}/kullanim-kosullari/` },
];

/** Profildeki onay listesinde metnin adı. acik_riza eski hesapların kayıtlarında görünür. */
export const CONSENT_NAMES: Record<ConsentType, string> = {
  kvkk_aydinlatma: "KVKK aydınlatma metni",
  acik_riza: "CV analizi için açık rıza",
  kullanim_kosullari: "Kullanım koşulları",
};
