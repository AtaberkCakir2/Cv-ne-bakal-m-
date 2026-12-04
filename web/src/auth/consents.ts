import type { components } from "../api/schema";
import { LEGAL_URL } from "../config";

export type ConsentType = components["schemas"]["ConsentType"];

/**
 * Onaylanan metnin sürümü; backend onayla birlikte saklar (consents.version). docs/yasal/*.md başındaki sürüm
 * satırıyla aynı olmalı (docs/yasal/README.md "Sürümleme"). Metin değişince burası da değişir.
 */
export const CONSENT_VERSION = "2026-12-taslak";

/**
 * Kayıt ekranındaki onay kutuları ve okunacak metnin adresi. Açık rıza ayrı sayfada yayımlanmıyor (README madde 3
 * kararı bekleniyor); aydınlatma metni CV analizini anlattığı için oraya gider. Mobil (mobile/src/auth/consents.ts) aynı.
 */
export const CONSENTS: { type: ConsentType; label: string; url: string }[] = [
  { type: "kvkk_aydinlatma", label: "KVKK aydınlatma metnini okudum.", url: `${LEGAL_URL}/aydinlatma/` },
  {
    type: "acik_riza",
    label: "CV'mdeki yetkinliklerin analiz için işlenmesine açık rıza veriyorum.",
    url: `${LEGAL_URL}/aydinlatma/`,
  },
  { type: "kullanim_kosullari", label: "Kullanım koşullarını kabul ediyorum.", url: `${LEGAL_URL}/kullanim-kosullari/` },
];

/** Profildeki onay listesinde metnin adı. */
export const CONSENT_NAMES: Record<ConsentType, string> = {
  kvkk_aydinlatma: "KVKK aydınlatma metni",
  acik_riza: "CV analizi için açık rıza",
  kullanim_kosullari: "Kullanım koşulları",
};
