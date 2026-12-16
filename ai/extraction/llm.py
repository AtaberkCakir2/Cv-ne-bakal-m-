"""Yetkinlik çıkarımı v2: yerel LLM (Ollama) + v1 sözlük sonucu (T-032).

    from extraction.llm import extract_skills_v2
    result = extract_skills_v2(masked_text, "tr")
    result.present_skills()   # contracts/analysis_result.schema.json: present_skills
    result.model              # {"name": ..., "prompt_version": ...} (T-044)

Girdi maskelenmiş CV metnidir (pii.mask); LLM'e sadece bu metin gider, istek yerel Ollama'yadır (karar #1).
Birleştirme kuralları:
- v1 (sözlük + kural) temeldir: taksonomideki yetkinlik, istek cümlesi ve ders satırı kuralları v1'den gelir.
- LLM'in taksonomiye eşlenen yetkinliği sadece v1'de de varsa kullanılır; v1'deki bilinmeyen seviye/yılı tamamlar.
  v1'de olmayan taksonomi yetkinliği alınmaz: ya v1 kuralı onu bilerek eledi ("Go öğrenmek istiyorum"), ya metinde yok.
- Taksonomide olmayan yetkinlik `verified=False` (doğrulanmamış) eklenir, ama sadece adı metinde geçiyorsa
  (halüsinasyon filtresi: metinde olmayan ad atılır).
- Doğrulanmamış ad yetkinliğe benzemeli (`extraction.unverified`): şehir, tarih, firma, unvan, başlık, yarım cümle ve
  sadece istek/yokluk cümlesinde ya da ders listesinde geçen ad atılır. En çok `MAX_UNVERIFIED` tane tutulur.
- LLM çalışmazsa (zaman aşımı, bozuk yanıt) v1 sonucu döner; `llm_error` hata kodunu taşır.
- Seviye sırası: CV'de yazılı ifade (v1: "Python (ileri düzey)") > deneyim süresi ve yeri (kodla,
  `extraction.experience`: ≥ 3 yıl iş → advanced, 1–3 yıl → intermediate, sadece proje/eğitimde → beginner) > LLM'in
  tahmini. Süreyi LLM hesaplayamıyor (T-055, v4 deneyi); kodla hesaplanınca seviye doğruluğu %36 → %72
  (ai/eval/report.md).

Prompt injection koruması (T-074):
- CV metni `<cv>…</cv>` arasında veri olarak gönderilir; prompt (v2) içindeki talimatların yok sayılmasını ister.
  Metindeki etiket taklitleri ve sohbet şablonu belirteçleri (`<|...|>`) gönderilmeden önce silinir: metin veri
  bloğundan çıkamaz.
- Metindeki görünmez karakterler (sıfır genişlikli boşluk vb.) silinir: araya görünmez karakter konmuş taklitler de
  yakalanır.
- Yanıt Pydantic ile doğrulanır (`LlmResponse`). Bozuk/şemaya uymayan yanıtta bir kez daha, farklı seed ile sorulur
  (aynı seed + aynı girdi Ollama'da aynı yanıtı verir); ikisi de başarısızsa v1 sözlük sonucuna düşülür. Zaman aşımında
  tekrar denenmez. Toplam bekleme süresini çağıran sınırlar (pipeline/analyze.py: transport kalan süreye göre).
- Model talimata uysa bile çıktı sınırlıdır: taksonomideki yetkinlik sadece v1'de de varsa, taksonomi dışı ad sadece
  metinde geçiyorsa kabul edilir (aşağıdaki birleştirme kuralları); CV'de olmayan yetkinlik eklenemez.

Prompt ve modelin metni/çıktısı loglanmaz; sadece sayılar loglanabilir.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from typing import Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator, ValidationError

from extraction.experience import evidence, evidence_level
from extraction.extract import ExtractedSkill, Level, extract_skills
from extraction.taxonomy import Lang, Matcher, Skill, default_matcher, fold
from extraction.unverified import CREDENTIAL, claimed, looks_like_skill
from prompts import ModelInfo, Prompt, get_prompt, model_info

DEFAULT_URL = "http://127.0.0.1:11434"
DEFAULT_MODEL = "llama3.1:8b"  # karar #26
TEMPERATURE = 0.1
SEED = 42  # tekrarlanabilirlik; ikinci denemede SEED + 1
# Analiz işçisi kapanırken 200 sn bekliyor (docker-compose worker-analysis); tek çağrı bunun altında kalmalı.
TIMEOUT_SECONDS = 150
# Bağlam penceresi (T-056 ölçümü): tek sayfalık CV + prompt ~800 token, ama 5 sayfalık yoğun CV ~6–7 bin token
# olabilir; pencere aşılırsa Ollama girdinin başını (sistem prompt'unu) sessizce keser. Öneri çağrısı da aynı değeri
# kullanır (recommendation.recommend): farklı num_ctx her çağrıda modeli yeniden yükletir.
# `OLLAMA_NUM_CTX` ile küçültülebilir (yavaş makinede 4096, ai/eval/performans.md "Kalan"); bkz. `num_ctx()`.
NUM_CTX = 8192
MIN_NUM_CTX = 2048
MAX_NUM_CTX = 32768
# LLM'e giden CV metninin üst sınırı (T-073). Pencere aşılırsa Ollama baştan keser ve sistem prompt'u (enjeksiyon
# koruması dahil) sessizce düşer. Ölçüldü (llama3.1:8b, sentetik Türkçe CV'ler): 16 bin karakter + sistem prompt'u
# 5.664 token (~2,8 karakter/token); 1024 token çıktıyla 8192'ye sığar. Kesilen kısım LLM'e gitmez ama v1 (sözlük)
# metnin tamamını okur.
MAX_LLM_CHARS = 16_000
# Çıktı sınırı: ölçülen en uzun çıkarım yanıtı 413 token. Model takılıp durmadan üretirse zaman aşımına kadar
# beklenmez; yarım JSON şemaya uymaz ve v1 sonucuna düşülür.
NUM_PREDICT = 1024
# Model çağrılar arasında bellekte kalsın: CPU'da yeniden yükleme her analize eklenir (T-056). Ollama varsayılanı 5 dk.
# `OLLAMA_KEEP_ALIVE` ile değiştirilir (ör. "-1" hep bellekte, "0" hemen boşalt).
DEFAULT_KEEP_ALIVE = "30m"
LEVELS: tuple[Level, ...] = ("beginner", "intermediate", "advanced", "unknown")
# `years` istenmez (prompt skill_extraction:v3, T-056): sonuca girmiyordu ve CPU'da çıktının ~%27'siydi. Yıl, v1'in
# metinden okuduğu değerdir; yanıtta yine de `years` gelirse (eski prompt) okunur.
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "skill": {"type": "string"},
                    "level": {"type": "string", "enum": list(LEVELS)},
                },
                "required": ["skill", "level"],
            },
        }
    },
    "required": ["skills"],
}

# Güven: v1 + LLM aynı yetkinliği bulduysa biraz artar; sadece LLM'in bulduğu doğrulanmamış ad düşüktür.
_BOTH_BONUS = 0.05
_MAX_CONFIDENCE = 0.99
_UNVERIFIED_CONFIDENCE = 0.3
_MAX_NAME_LEN = 60
_MAX_YEARS = 50
MAX_UNVERIFIED = 15  # sonuç listesini doğrulanmamış adlar doldurmasın
ATTEMPTS = 2  # bozuk yanıtta toplam deneme (T-074)
_DATA_OPEN, _DATA_CLOSE = "<cv>", "</cv>"
# Metnin veri bloğundan çıkmasını sağlayabilecek diziler: etiket taklidi ve sohbet şablonu belirteçleri.
_BREAKOUT = re.compile(r"<\s*/?\s*cv\s*>|<\|[^|<>]{0,40}\|>", re.IGNORECASE)
# Görünmez karakterler (NFKC bunları silmez): taklidin arasına konup filtreyi atlatmasın (#158 incelemesi).
_INVISIBLE = re.compile("[\u00ad\u200b-\u200f\u2060-\u2064\ufeff]")
# Adın sonundaki sürüm, ek ve tür sözü: "Python 3.11", "REST API'leri", "REST APIs", "Go programlama dili".
_NAME_TAIL = re.compile(
    r"(?:\s+v?\d+(?:\.\d+)*(?:\+|\.x)?|['’][^\W\d_]+|(?<=\bAPI)s|\s+(?:programlama\s+dili|programming\s+language|framework(?:ü)?))$",
    re.IGNORECASE,
)
_NAME_LEVEL = re.compile(r"^(?:temel|orta|ileri|basic|intermediate|advanced)\s+(?:düzey\s+|seviye\s+)?", re.IGNORECASE)
_SPLIT = re.compile(r"\s*(?:/|&|,|\+| ve | and )\s*")
_CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])")  # "ScrumMaster" → "Scrum Master"

LlmErrorCode = Literal["LLM_TIMEOUT", "INTERNAL"]
Transport = Callable[[dict[str, Any]], dict[str, Any]]
"""Ollama /api/chat isteği → yanıt JSON'u. Testlerde sahtesi verilir."""
# Akışlı istekte (`"stream": true`) süre dolunca o ana kadar gelen yanıt bu `done_reason` ile döner (go-live #32):
# production'da (GTX 1650, model GPU'ya sığmıyor) üretim ~5 token/sn; tam yanıtı beklemek yerine tamamlanmış öğeler
# tutulur. Bağlantı kapanınca Ollama üretimi bırakır, sonraki çağrı (öneri) kuyrukta beklemez.
DEADLINE = "deadline"


class LlmError(Exception):
    def __init__(self, code: LlmErrorCode) -> None:
        super().__init__(code)
        self.code: LlmErrorCode = code


@dataclass(frozen=True)
class LlmSkill:
    name: str
    level: Level
    years: int | None


@dataclass
class MergedSkill:
    skill: str  # taksonomideki standart ad; doğrulanmamışsa LLM'in yazdığı ad
    slug: str | None
    level: Level
    years: int | None
    confidence: float
    verified: bool
    source: Literal["v1", "llm", "both"]


@dataclass
class ExtractionResult:
    skills: list[MergedSkill]
    model: ModelInfo
    llm_error: LlmErrorCode | None = None
    rejected: int = field(default=0)  # LLM'in atılan önerileri (metinde yok / v1 kuralı eledi)
    llm_partial: bool = False  # LLM yanıtı süre/çıktı sınırında kesildi, tamamlanmış öğeler kullanıldı

    def present_skills(self) -> list[dict[str, Any]]:
        """contracts/analysis_result.schema.json → present_skills."""
        return [
            {"skill": s.skill, "level": s.level, "confidence": round(s.confidence, 2), "verified": s.verified}
            for s in self.skills
        ]


def keep_alive() -> str | int:
    """Ollama `keep_alive`: "30m" gibi süre ya da saniye (-1: hep bellekte, 0: hemen boşalt)."""
    value = os.environ.get("OLLAMA_KEEP_ALIVE", "").strip() or DEFAULT_KEEP_ALIVE
    return int(value) if value.lstrip("-").isdigit() else value


def num_ctx() -> int:
    """Bağlam penceresi: `OLLAMA_NUM_CTX` (2048–32768) ya da `NUM_CTX`. Geçersiz değer yok sayılır.

    Çıkarım ve öneri aynı değeri kullanmalı: farklı pencere modeli her çağrıda yeniden yükletir."""
    value = os.environ.get("OLLAMA_NUM_CTX", "").strip()
    if value.isdigit() and MIN_NUM_CTX <= int(value) <= MAX_NUM_CTX:
        return int(value)
    return NUM_CTX


def max_llm_chars(ctx: int | None = None) -> int:
    """LLM'e giden CV metninin üst sınırı. Pencere `NUM_CTX`'ten küçükse çıktı payı (`NUM_PREDICT`) düşülerek
    orantılı küçültülür: pencere aşılırsa Ollama sistem prompt'unu (enjeksiyon koruması dahil) sessizce keser
    (T-073)."""
    ctx = num_ctx() if ctx is None else ctx
    if ctx >= NUM_CTX:
        return MAX_LLM_CHARS
    return MAX_LLM_CHARS * (ctx - NUM_PREDICT) // (NUM_CTX - NUM_PREDICT)


def ollama_transport(url: str | None = None, timeout: float = TIMEOUT_SECONDS) -> Transport:
    base = (url or os.environ.get("OLLAMA_URL") or DEFAULT_URL).rstrip("/")
    if not base.startswith(("http://", "https://")):
        raise ValueError("OLLAMA_URL http(s) olmalı")

    def send(body: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(  # noqa: S310 (şema yukarıda denetlendi; yerel Ollama)
            base + "/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
        )
        deadline = time.monotonic() + timeout
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
                data: dict[str, Any] = _read_stream(resp, deadline) if body.get("stream") else json.loads(resp.read())
        except LlmError:
            raise
        except TimeoutError:
            raise LlmError("LLM_TIMEOUT") from None
        except urllib.error.URLError as e:
            # Yanıt gövdesi ve hata ayrıntısı loglanmaz: içinde CV parçası olabilir.
            code: LlmErrorCode = "LLM_TIMEOUT" if isinstance(e.reason, TimeoutError) else "INTERNAL"
            raise LlmError(code) from None
        except (OSError, ValueError, http.client.HTTPException):
            # HTTPException: bağlantı yanıtın ortasında koptu (IncompleteRead) vb.; v1 yedeğine düşülür.
            raise LlmError("INTERNAL") from None
        return data

    return send


def _read_stream(resp: Any, deadline: float) -> dict[str, Any]:
    """Ollama'nın satır satır JSON akışı → tek yanıt. Süre dolar veya bağlantı koparsa gelen kısım
    `done_reason=DEADLINE` ile döner; hiç metin gelmediyse `LLM_TIMEOUT`."""
    parts: list[str] = []
    try:
        for line in resp:
            if not line.strip():
                continue
            chunk = json.loads(line)
            if not isinstance(chunk, dict) or "error" in chunk:
                raise LlmError("INTERNAL")  # hata metni loglanmaz
            message = chunk.get("message")
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                parts.append(message["content"])
            if chunk.get("done"):
                return {"message": {"content": "".join(parts)}, "done_reason": chunk.get("done_reason")}
            left = deadline - time.monotonic()
            if left <= 0:
                break
            _socket_timeout(resp, left)
    except (OSError, http.client.HTTPException):  # TimeoutError da OSError'dır
        pass
    if not "".join(parts).strip():
        raise LlmError("LLM_TIMEOUT")
    return {"message": {"content": "".join(parts)}, "done_reason": DEADLINE}


def _socket_timeout(resp: Any, seconds: float) -> None:
    """Sonraki okuma bitiş zamanını aşmasın (model takılırsa); soket bulunamazsa ilk zaman aşımı geçerli kalır."""
    sock = getattr(getattr(getattr(resp, "fp", None), "raw", None), "_sock", None)
    if sock is not None:
        sock.settimeout(max(seconds, 0.01))


def read_json(response: dict[str, Any]) -> tuple[Any, bool]:
    """(yanıtın JSON'u, yarım mı). Çıktı sınırına (`length`) veya süreye (`DEADLINE`) takılan yanıtta tamamlanmış
    öğeler kalır, son yarım öğe atılır. Okunamazsa `ValueError`/`KeyError`/`TypeError`."""
    content = response["message"]["content"]
    cut = response.get("done_reason") in ("length", DEADLINE)
    try:
        return json.loads(content), False
    except ValueError:
        if not cut:
            raise
    return json.loads(_close_list(content)), True


def _level(value: object) -> Level:
    return value if isinstance(value, str) and value in LEVELS else "unknown"


def _years(value: object) -> int | None:
    ok = isinstance(value, int) and not isinstance(value, bool) and 0 < value <= _MAX_YEARS
    return value if ok else None  # type: ignore[return-value]


def _name(value: object) -> object:
    return " ".join(value.split()) if isinstance(value, str) else value


class LlmItem(BaseModel):
    """Yanıttaki tek yetkinlik. Seviye/yıl bozuksa bilinmiyor sayılır; ad bozuksa öğe atılır."""

    skill: Annotated[str, BeforeValidator(_name)]
    level: Annotated[Level, BeforeValidator(_level)] = "unknown"
    years: Annotated[int | None, BeforeValidator(_years)] = None


class LlmResponse(BaseModel):
    """Yanıtın kabı: `skills` liste olmalı. Öğeler tek tek doğrulanır (biri bozuksa diğerleri kalır)."""

    skills: list[Any]

    def items(self) -> list[LlmSkill]:
        out: list[LlmSkill] = []
        for raw in self.skills:
            try:
                item = LlmItem.model_validate(raw)
            except ValidationError:
                continue
            if item.skill and len(item.skill) <= _MAX_NAME_LEN:
                out.append(LlmSkill(item.skill, item.level, item.years))
        return out


def as_data(text: str) -> str:
    """CV metnini veri bloğuna koyar; bloğu kapatabilecek etiket ve sohbet belirteçleri silinir (T-074).
    `max_llm_chars()`'tan uzun metin kelime sınırından kesilir (T-073)."""
    clean = _BREAKOUT.sub(" ", _INVISIBLE.sub("", text))
    limit = max_llm_chars()
    if len(clean) > limit:
        cut = clean.rfind(" ", 0, limit)
        clean = clean[: cut if cut > 0 else limit]
    return f"{_DATA_OPEN}\n{clean}\n{_DATA_CLOSE}"


def llm_skills(
    text: str, transport: Transport, *, model: str, prompt: Prompt, info: dict[str, Any] | None = None
) -> list[LlmSkill]:
    """Ollama'dan JSON şemasıyla yetkinlik listesi. Şemaya uymayan öğe atılır.

    Yanıt hiç okunamazsa bir kez daha, farklı seed ile sorulur (`ATTEMPTS`); yine olmazsa `LlmError("INTERNAL")`.
    Zaman aşımı hemen yükseltilir: ikinci deneme analiz süresini aşar. Süre dolduğunda gelen yarım yanıtın
    tamamlanmış öğeleri kullanılır (`info["partial"] = True`); tek öğe bile tamamlanmadıysa `LLM_TIMEOUT`.
    """
    body: dict[str, Any] = {
        "model": model,
        "messages": [{"role": "system", "content": prompt.text}, {"role": "user", "content": as_data(text)}],
        "stream": True,
        "format": SCHEMA,
        "keep_alive": keep_alive(),
        "options": {"temperature": TEMPERATURE, "seed": SEED, "num_ctx": num_ctx(), "num_predict": NUM_PREDICT},
    }
    for attempt in range(ATTEMPTS):
        response = transport({**body, "options": {**body["options"], "seed": SEED + attempt}})
        try:
            data, partial = read_json(response)
            items = LlmResponse.model_validate(data).items()
        except (KeyError, TypeError, ValueError):  # ValidationError da ValueError'dır
            if isinstance(response, dict) and response.get("done_reason") == DEADLINE:
                raise LlmError("LLM_TIMEOUT") from None  # süre bitti; ikinci deneme beklenmez
            continue
        if info is not None:
            info["partial"] = partial
        return items
    raise LlmError("INTERNAL")


def _close_list(content: str) -> str:
    """Çıktı sınırına (`NUM_PREDICT`) takılıp yarıda kesilen yanıt: tamamlanmış öğeler kalır, son yarım öğe atılır.
    Aynı uzun yanıtı ikinci kez beklemekten (CPU'da ~2 dk) ve sonra v1'e düşmekten iyidir."""
    end = content.rfind("}")
    return content[: end + 1] + "]}" if end >= 0 and not content.rstrip().endswith("]}") else content


def merge(text: str, v1: list[ExtractedSkill], llm: list[LlmSkill], matcher: Matcher) -> tuple[list[MergedSkill], int]:
    """(birleşik liste, atılan LLM önerisi sayısı). Sıra: önce v1 sırası, sonra doğrulanmamışlar."""
    merged = {
        s.slug: MergedSkill(s.skill, s.slug, s.level, s.years, s.confidence, verified=True, source="v1") for s in v1
    }
    unverified: dict[str, MergedSkill] = {}
    rejected = 0
    folded_text = fold(text, "tr")
    for item in llm:
        skills = _to_taxonomy(item.name, matcher)
        if skills is None:
            key = fold(item.name, "tr")
            if key in unverified:
                continue
            if (
                "[" in item.name
                or len(unverified) >= MAX_UNVERIFIED
                or not _appears(key, folded_text)
                or not looks_like_skill(item.name)
                or not claimed(text, key)
            ):
                rejected += 1
                continue
            unverified[key] = MergedSkill(
                item.name, None, item.level, item.years, _UNVERIFIED_CONFIDENCE, verified=False, source="llm"
            )
            continue
        for skill in skills:
            current = merged.get(skill.slug)
            if current is None:
                rejected += 1
                continue
            if current.source == "v1":
                current.source = "both"
                current.confidence = min(_MAX_CONFIDENCE, current.confidence + _BOTH_BONUS)
            if current.level == "unknown":
                current.level = item.level
            if current.years is None:
                current.years = item.years
    return list(merged.values()) + list(unverified.values()), rejected


def extract_skills_v2(
    text: str,
    lang: Lang = "tr",
    *,
    transport: Transport | None = None,
    model: str | None = None,
    prompt: Prompt | None = None,
    matcher: Matcher | None = None,
    today: date | None = None,
) -> ExtractionResult:
    """`today`: "halen" süren işlerin bitişi (varsayılan bugün; testlerde sabitlenir)."""
    matcher = matcher or default_matcher()
    model = model or os.environ.get("OLLAMA_MODEL") or DEFAULT_MODEL
    prompt = prompt or get_prompt("skill_extraction")
    v1 = extract_skills(text, lang, matcher=matcher)
    info: dict[str, Any] = {}
    try:
        llm = llm_skills(text, transport or ollama_transport(), model=model, prompt=prompt, info=info)
    except LlmError as e:
        fallback = [
            MergedSkill(s.skill, s.slug, s.level, s.years, s.confidence, verified=True, source="v1") for s in v1
        ]
        apply_evidence_levels(text, v1, fallback, matcher, today)
        return ExtractionResult(fallback, model_info(model, prompt), llm_error=e.code)
    skills, rejected = merge(text, v1, llm, matcher)
    apply_evidence_levels(text, v1, skills, matcher, today)
    return ExtractionResult(skills, model_info(model, prompt), rejected=rejected, llm_partial=bool(info.get("partial")))


def apply_evidence_levels(
    text: str, v1: list[ExtractedSkill], skills: list[MergedSkill], matcher: Matcher, today: date | None = None
) -> None:
    """Yazılı seviyesi olmayan taksonomi yetkinliklerine deneyim süresi/yerinden seviye (yerinde değiştirir)."""
    written = {s.slug for s in v1 if s.level != "unknown"}
    found = evidence(text, matcher, today)
    for s in skills:
        if s.slug is None or s.slug in written:
            continue
        level = evidence_level(found.get(s.slug))
        if level is not None:
            s.level = level


def _to_taxonomy(name: str, matcher: Matcher) -> list[Skill] | None:
    """Adın tamamı bir taksonomi adı/eş anlamlısıysa o yetkinlik; "Git & GitHub" gibi birleşikler parçalanır.
    Sertifika adı tek bir yetkinlik içeriyorsa o yetkinlik: "AWS Certified Developer" → AWS, "Certified ScrumMaster"
    → Scrum (etiketleme kılavuzu)."""
    whole = _exact(name, matcher) or _exact(_NAME_TAIL.sub("", _NAME_LEVEL.sub("", name)), matcher)
    if whole is not None:
        return [whole]
    if CREDENTIAL.search(fold(name, "tr")):
        spaced = _CAMEL.sub(" ", name)
        named = {m.skill.slug: m.skill for m in matcher.mentions(spaced, "en")}
        if len(named) == 1:
            return list(named.values())
    parts = [p for p in _SPLIT.split(name) if p.strip()]
    if len(parts) > 1:
        found = [_exact(p, matcher) for p in parts]
        if all(found):
            return [s for s in found if s is not None]
    return None


def _exact(name: str, matcher: Matcher) -> Skill | None:
    name = name.strip()
    mentions = matcher.mentions(name, "tr")
    if len(mentions) == 1 and mentions[0].start == 0 and mentions[0].end == len(name):
        return mentions[0].skill
    return None


def _appears(folded_name: str, folded_text: str) -> bool:
    return re.search(rf"(?<![\w#+.]){re.escape(folded_name)}(?![\w#+]|\.\w)", folded_text) is not None
