import type { components } from "../api/schema";
import { LEGAL_URL } from "../config";

export type ConsentType = components["schemas"]["ConsentType"];

/**
 * Onaylanan metnin sürümü; web/src/auth/consents.ts ile aynı olmalı (backend onayla birlikte saklar). Metin değişince
 * ikisi birlikte değişir.
 */
export const CONSENT_VERSION = "2026-12";

/**
 * Kayıt ekranındaki onay kutuları ve metnin yayınlandığı sayfa (yasal site, T-065). Açık rıza istenmez: CV analizinin
 * hukuki sebebi sözleşmenin ifası (karar #45). web/src/auth/consents.ts ile aynı olmalı.
 */
export const CONSENTS: { type: ConsentType; label: string; url: string }[] = [
  { type: "kvkk_aydinlatma", label: "KVKK aydınlatma metnini okudum.", url: `${LEGAL_URL}/aydinlatma/` },
  { type: "kullanim_kosullari", label: "Kullanım koşullarını kabul ediyorum.", url: `${LEGAL_URL}/kullanim-kosullari/` },
];

/** Profildeki onay listesinde metnin adı (web ile aynı). acik_riza eski hesapların kayıtlarında görünür. */
export const CONSENT_NAMES: Record<ConsentType, string> = {
  kvkk_aydinlatma: "KVKK aydınlatma metni",
  acik_riza: "CV analizi için açık rıza",
  kullanim_kosullari: "Kullanım koşulları",
};
