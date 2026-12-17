"""Analiz kayıtları (T-039, T-048). CV içeriği yok: sadece SHA-256 özeti ve sayfa sayısı (karar #9)."""

import uuid
from datetime import datetime
from typing import Protocol

from sqlalchemy import ColumnElement, delete, func, select, text, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session, joinedload, selectinload

from app.db.enums import AnalysisErrorCode, AnalysisStatus
from app.db.models import (
    Analysis,
    AnalysisRecommendation,
    AnalysisSkill,
    AnalysisUnverifiedSkill,
    Feedback,
    Resource,
    Role,
    Skill,
)

_UNFINISHED = (AnalysisStatus.QUEUED, AnalysisStatus.PROCESSING)


class AnalysisRepository(Protocol):
    def role_exists(self, role_id: int) -> bool: ...
    def add(self, user_id: uuid.UUID, target_role_id: int, cv_sha256: str, cv_pages: int) -> uuid.UUID: ...
    def copy_cached(
        self, user_id: uuid.UUID, target_role_id: int, cv_sha256: str, cv_pages: int
    ) -> uuid.UUID | None: ...
    def discard(self, analysis_id: uuid.UUID) -> None: ...
    def get_owned(self, analysis_id: uuid.UUID, user_id: uuid.UUID) -> Analysis | None: ...
    def fail_stale(self, user_id: uuid.UUID, created_before: datetime) -> None: ...
    def list_owned(self, user_id: uuid.UUID, limit: int, offset: int) -> tuple[list[Analysis], int]: ...
    def delete_owned(self, analysis_id: uuid.UUID, user_id: uuid.UUID) -> bool: ...
    def skill_names(self, skill_ids: set[int]) -> dict[int, str]: ...
    def resources(self, resource_ids: set[int]) -> dict[int, Resource]: ...
    def save_feedback(self, analysis_id: uuid.UUID, rating: int, comment: str | None) -> None: ...


def _owned(user_id: uuid.UUID) -> tuple[ColumnElement[bool], ...]:
    """Kullanıcının silinmemiş analizleri. Her sorgu bu koşulla yazılır: başkasının analizi görünmez (IDOR)."""
    return (Analysis.user_id == user_id, Analysis.deleted_at.is_(None))


class SqlAnalysisRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def role_exists(self, role_id: int) -> bool:
        return self.session.scalar(select(Role.id).where(Role.id == role_id, Role.is_active)) is not None

    def add(self, user_id: uuid.UUID, target_role_id: int, cv_sha256: str, cv_pages: int) -> uuid.UUID:
        analysis = Analysis(user_id=user_id, target_role_id=target_role_id, cv_sha256=cv_sha256, cv_pages=cv_pages)
        self.session.add(analysis)
        # Kuyruğa vermeden önce commit: işçi kaydı hemen okuyabilmeli.
        self.session.commit()
        return analysis.id

    def copy_cached(self, user_id: uuid.UUID, target_role_id: int, cv_sha256: str, cv_pages: int) -> uuid.UUID | None:
        """Sonuç önbelleği (ai/eval/performans.md): aynı CV ve pozisyon için kullanıcının geçerli bir sonucu varsa
        kuyruğa iş koymadan kopyalar ve yeni analizin kimliğini döner; yoksa None.

        Geçerli sonuç: aynı kullanıcı (başkasının analizi kopyalanmaz), aynı `cv_sha256` + `target_role_id`, durumu
        `done`, güncel model ve prompt sürümüyle üretilmiş ve ilan istatistikleri ondan sonra yenilenmemiş. API
        sürecinde AI modülü kurulu değil; güncel sürüm, son tamamlanan analizin sürümüdür. İstatistik yenilemesinden
        önce oluşturulan analiz eski talep oranlarını kullanmış olabilir: karşılaştırma `created_at` ile yapılır.

        Bilinen sınır: AI modülü yedek yola düştüğünde (LLM/embedding hatası) sonuç aynı sürümle `done` yazılır ve
        ayırt edilemez; böyle bir sonuç da gece yenilemesine kadar kopyalanabilir.
        """
        current = (
            select(Analysis.model_name, Analysis.prompt_version)
            # Sadece işçinin ürettiği analizler (kopyada süre yok): kopyalar eski sürümü "güncel" tutmasın.
            .where(
                Analysis.status == AnalysisStatus.DONE,
                Analysis.model_name.is_not(None),
                Analysis.duration_ms.is_not(None),
            )
            .order_by(Analysis.completed_at.desc().nulls_last())
            .limit(1)
        )
        version = self.session.execute(current).first()
        if version is None:
            return None
        stats_at = self.session.scalar(text("SELECT max(computed_at) FROM role_skill_stats"))
        if stats_at is None:  # istatistik boş: tazelik bilinmiyor, önbellek kullanılmaz
            return None
        query = (
            select(Analysis)
            .options(
                selectinload(Analysis.skills),
                selectinload(Analysis.unverified_skills),
                selectinload(Analysis.recommendations),
            )
            .where(
                *_owned(user_id),
                Analysis.cv_sha256 == cv_sha256,
                Analysis.target_role_id == target_role_id,
                Analysis.status == AnalysisStatus.DONE,
                Analysis.model_name == version.model_name,
                Analysis.prompt_version == version.prompt_version,
                Analysis.created_at > stats_at,
            )
            .order_by(Analysis.created_at.desc())
            .limit(1)
        )
        source = self.session.scalar(query)
        if source is None:
            return None
        copy = Analysis(
            user_id=user_id,
            target_role_id=target_role_id,
            status=AnalysisStatus.DONE,
            cv_sha256=cv_sha256,
            cv_pages=cv_pages,
            match_score=source.match_score,
            postings_analyzed=source.postings_analyzed,
            model_name=source.model_name,
            prompt_version=source.prompt_version,
            completed_at=func.now(),
            # duration_ms boş: kopya, yönetim panelindeki ortalama analiz süresini düşürmesin.
            skills=[
                AnalysisSkill(
                    skill_id=s.skill_id,
                    kind=s.kind,
                    level=s.level,
                    confidence=s.confidence,
                    demand_ratio=s.demand_ratio,
                    priority=s.priority,
                )
                for s in source.skills
            ],
            unverified_skills=[
                AnalysisUnverifiedSkill(name=u.name, level=u.level, confidence=u.confidence)
                for u in source.unverified_skills
            ],
            recommendations=[
                AnalysisRecommendation(
                    skill_id=r.skill_id, resource_id=r.resource_id, rank=r.rank, reason_text=r.reason_text
                )
                for r in source.recommendations
            ],
        )
        self.session.add(copy)
        self.session.commit()
        return copy.id

    def discard(self, analysis_id: uuid.UUID) -> None:
        """Kuyruğa giremeyen analizin satırını siler: hiç başlamadı, kullanıcı 503 aldı ve geçmişinde görünmemeli.

        Başarısız satır olarak kalsaydı kuyruk dolduğunda hata oranı uyarısı (AnalizHatalari) yanlış tetiklenirdi.
        """
        analysis = self.session.get(Analysis, analysis_id)
        if analysis is not None:
            self.session.delete(analysis)
            self.session.commit()

    def get_owned(self, analysis_id: uuid.UUID, user_id: uuid.UUID) -> Analysis | None:
        return self.session.scalar(
            select(Analysis)
            .options(
                joinedload(Analysis.target_role),
                selectinload(Analysis.skills),
                selectinload(Analysis.unverified_skills),
                selectinload(Analysis.recommendations),
                selectinload(Analysis.feedback),
            )
            .where(Analysis.id == analysis_id, *_owned(user_id))
        )

    def fail_stale(self, user_id: uuid.UUID, created_before: datetime) -> None:
        """Askıda kalan (işçi öldü, sert süre sınırı) analizleri başarısız sayar; liste de sonsuza dek beklemesin."""
        result = self.session.execute(
            update(Analysis)
            .where(*_owned(user_id), Analysis.status.in_(_UNFINISHED), Analysis.created_at < created_before)
            .values(status=AnalysisStatus.FAILED, error_code=AnalysisErrorCode.INTERNAL, completed_at=func.now())
            # fetch: oturumdaki nesneler sadece veritabanında gerçekten değişen satırlar için güncellenir
            # (işçi arada DONE yazdıysa satır koşula uymaz ve nesne de değişmez).
            .execution_options(synchronize_session="fetch")
        )
        if getattr(result, "rowcount", 0):
            self.session.commit()

    def list_owned(self, user_id: uuid.UUID, limit: int, offset: int) -> tuple[list[Analysis], int]:
        total = self.session.scalar(select(func.count()).select_from(Analysis).where(*_owned(user_id))) or 0
        rows = self.session.scalars(
            select(Analysis)
            .options(joinedload(Analysis.target_role))
            .where(*_owned(user_id))
            .order_by(Analysis.created_at.desc(), Analysis.id)
            .limit(limit)
            .offset(offset)
        )
        return list(rows), total

    def delete_owned(self, analysis_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """Analiz hemen kalıcı silinir (#214); yetkinlikler, öneriler ve geri bildirim CASCADE ile gider.
        Kuyrukta veya işlenirken silinirse işçi satırı bulamaz ve sonuç yazmaz (analysis_runner kilitleyip okur)."""
        result = self.session.execute(delete(Analysis).where(Analysis.id == analysis_id, *_owned(user_id)))
        self.session.commit()
        return bool(getattr(result, "rowcount", 0))

    def skill_names(self, skill_ids: set[int]) -> dict[int, str]:
        if not skill_ids:
            return {}
        rows = self.session.execute(select(Skill.id, Skill.canonical_name).where(Skill.id.in_(skill_ids)))
        return dict(rows.tuples().all())

    def resources(self, resource_ids: set[int]) -> dict[int, Resource]:
        if not resource_ids:
            return {}
        return {r.id: r for r in self.session.scalars(select(Resource).where(Resource.id.in_(resource_ids)))}

    def save_feedback(self, analysis_id: uuid.UUID, rating: int, comment: str | None) -> None:
        """Analiz başına tek geri bildirim; tekrar gönderilirse güncellenir (aynı anda iki istek de güvenli)."""
        values = {"rating": rating, "comment": comment}
        self.session.execute(
            pg_insert(Feedback)
            .values(analysis_id=analysis_id, **values)
            .on_conflict_do_update(index_elements=[Feedback.analysis_id], set_={**values, "updated_at": func.now()})
        )
        self.session.commit()
        self.session.expire_all()  # ilişkili Analysis.feedback yeniden okunsun
