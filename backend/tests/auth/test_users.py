"""T-049 profil ve KVKK uçları; gerçek PostgreSQL üzerinde (tests/auth/conftest.py)."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.db.enums import AnalysisStatus, SkillCategory, SkillKind, TokenPurpose
from app.db.models import Analysis, AnalysisSkill, AuditLog, Consent, RefreshToken, Role, Skill, User, UserToken
from app.services.users import ProfileChanges, UserError, UserService, purge_deleted_users, purge_expired_records
from tests.auth.test_auth_flow import API, CONSENTS, EMAIL, PASSWORD, bearer, login, register


@pytest.fixture
def client(auth_app: FastAPI) -> Iterator[TestClient]:
    with TestClient(auth_app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture
def role(db_sessionmaker: sessionmaker[Session]) -> Role:
    # roles tablosu testler arasında boşaltılmaz; varsa olanı kullan.
    with db_sessionmaker() as s:
        found = s.scalar(select(Role).where(Role.slug == "test-backend"))
        if found is None:
            found = Role(name="Test Backend", slug="test-backend")
            s.add(found)
            s.commit()
        return found


def signed_in(client: TestClient) -> dict[str, str]:
    register(client)
    return bearer(login(client)["access_token"])


def test_me_includes_target_role(client: TestClient) -> None:
    headers = signed_in(client)
    body = client.get(f"{API}/users/me", headers=headers).json()
    assert body["email"] == EMAIL
    assert body["target_role"] is None


def test_patch_updates_only_sent_fields(client: TestClient, role: Role) -> None:
    headers = signed_in(client)
    response = client.patch(f"{API}/users/me", headers=headers, json={"full_name": "  Deneme Öğrenci  "})
    assert response.status_code == 200
    assert response.json()["full_name"] == "Deneme Öğrenci"

    body = client.patch(f"{API}/users/me", headers=headers, json={"target_role_id": role.id}).json()
    assert body["target_role"] == {"id": role.id, "slug": "test-backend", "name": "Test Backend"}
    assert body["full_name"] == "Deneme Öğrenci"  # gönderilmeyen alan değişmedi

    body = client.patch(f"{API}/users/me", headers=headers, json={"target_role_id": None, "full_name": ""}).json()
    assert body["target_role"] is None and body["full_name"] is None


def test_patch_rejects_unknown_or_inactive_role(
    client: TestClient, role: Role, db_sessionmaker: sessionmaker[Session]
) -> None:
    headers = signed_in(client)
    assert client.patch(f"{API}/users/me", headers=headers, json={"target_role_id": 999_999}).status_code == 422
    with db_sessionmaker() as s:
        s.get_one(Role, role.id).is_active = False
        s.commit()
    try:
        assert client.patch(f"{API}/users/me", headers=headers, json={"target_role_id": role.id}).status_code == 422
    finally:
        with db_sessionmaker() as s:
            s.get_one(Role, role.id).is_active = True
            s.commit()


def test_consents_are_versioned_and_never_overwritten(client: TestClient) -> None:
    headers = signed_in(client)
    assert len(client.get(f"{API}/users/me/consents", headers=headers).json()) == 3

    new = {"consents": [{"consent_type": "kvkk_aydinlatma", "version": "2027-01"}]}
    after = client.post(f"{API}/users/me/consents", headers=headers, json=new).json()
    assert len(after) == 4
    assert {c["version"] for c in after if c["consent_type"] == "kvkk_aydinlatma"} == {"2026-12", "2027-01"}

    # Aynı sürüm tekrar gelirse yeni satır eklenmez (500 de vermez).
    assert len(client.post(f"{API}/users/me/consents", headers=headers, json=new).json()) == 4
    dup = {"consents": [CONSENTS[0], CONSENTS[0]]}
    assert client.post(f"{API}/users/me/consents", headers=headers, json=dup).status_code == 422


def test_explicit_consent_can_be_withdrawn_and_given_again(
    client: TestClient, db_sessionmaker: sessionmaker[Session]
) -> None:
    headers = signed_in(client)
    url = f"{API}/users/me/consents"
    response = client.delete(f"{url}/acik_riza", headers=headers)
    assert response.status_code == 200
    by_type = {c["consent_type"]: c for c in response.json()}
    assert by_type["acik_riza"]["withdrawn_at"] is not None
    assert by_type["kvkk_aydinlatma"]["withdrawn_at"] is None and by_type["kullanim_kosullari"]["withdrawn_at"] is None

    # Tekrarlanabilir: zaman değişmez, ikinci denetim kaydı yazılmaz.
    again = {c["consent_type"]: c for c in client.delete(f"{url}/acik_riza", headers=headers).json()}
    first_time = datetime.fromisoformat(by_type["acik_riza"]["withdrawn_at"])
    assert datetime.fromisoformat(again["acik_riza"]["withdrawn_at"]) == first_time
    with db_sessionmaker() as session:
        actions = session.scalars(select(AuditLog.action).where(AuditLog.action == "consent.withdraw")).all()
    assert len(actions) == 1

    # Aynı sürüm yeniden onaylanınca eski satır ispat olarak kalır, yeni satır yürürlüğe girer.
    version = next(c["version"] for c in CONSENTS if c["consent_type"] == "acik_riza")
    body = {"consents": [{"consent_type": "acik_riza", "version": version}]}
    rows = [c for c in client.post(url, headers=headers, json=body).json() if c["consent_type"] == "acik_riza"]
    assert sorted(c["withdrawn_at"] is None for c in rows) == [False, True]

    exported = client.get(f"{API}/users/me/export", headers=headers).json()["consents"]
    assert any(c["withdrawn_at"] for c in exported)


def test_withdraw_covers_all_versions_and_only_my_consents(client: TestClient) -> None:
    register(client, "diger@example.com")
    headers = signed_in(client)
    url = f"{API}/users/me/consents"
    new = {"consents": [{"consent_type": "acik_riza", "version": "2027-01"}]}
    client.post(url, headers=headers, json=new)

    rows = [c for c in client.delete(f"{url}/acik_riza", headers=headers).json() if c["consent_type"] == "acik_riza"]
    assert len(rows) == 2 and all(c["withdrawn_at"] for c in rows)

    other_headers = bearer(login(client, "diger@example.com")["access_token"])
    assert all(c["withdrawn_at"] is None for c in client.get(url, headers=other_headers).json())


@pytest.mark.parametrize("consent_type", ["kvkk_aydinlatma", "kullanim_kosullari"])
def test_only_explicit_consent_can_be_withdrawn(client: TestClient, consent_type: str) -> None:
    headers = signed_in(client)
    response = client.delete(f"{API}/users/me/consents/{consent_type}", headers=headers)
    assert response.status_code == 422
    assert all(c["withdrawn_at"] is None for c in client.get(f"{API}/users/me/consents", headers=headers).json())


def test_withdraw_needs_login_and_a_known_type(client: TestClient) -> None:
    assert client.delete(f"{API}/users/me/consents/acik_riza").status_code == 401
    headers = signed_in(client)
    assert client.delete(f"{API}/users/me/consents/yok", headers=headers).status_code == 422


def test_export_contains_my_data_but_not_secrets(
    client: TestClient, role: Role, db_sessionmaker: sessionmaker[Session]
) -> None:
    headers = signed_in(client)
    with db_sessionmaker() as s:
        user = s.scalars(select(User)).one()
        skill = s.scalar(select(Skill).where(Skill.slug == "test-python"))
        if skill is None:
            skill = Skill(canonical_name="TestPython", slug="test-python", category=SkillCategory.DIL)
            s.add(skill)
            s.flush()
        analysis = Analysis(
            user_id=user.id, target_role_id=role.id, status=AnalysisStatus.DONE, cv_sha256="a" * 64, cv_pages=2
        )
        s.add(analysis)
        s.flush()
        s.add(AnalysisSkill(analysis_id=analysis.id, skill_id=skill.id, kind=SkillKind.PRESENT))
        s.commit()

    response = client.get(f"{API}/users/me/export", headers=headers)
    assert response.status_code == 200
    assert "attachment" in response.headers["content-disposition"]
    data = response.json()
    assert data["profile"]["email"] == EMAIL
    assert len(data["consents"]) == 3 and len(data["sessions"]) == 1
    assert data["analyses"][0]["cv_sha256"] == "a" * 64
    assert data["analyses"][0]["skills"][0]["skill"] == "TestPython"
    text = response.text
    for secret in ("password_hash", "token_hash", "ip_hash", "argon2"):
        assert secret not in text
    with db_sessionmaker() as s:
        assert s.scalar(select(AuditLog.action).where(AuditLog.action == "data.export")) == "data.export"


def test_delete_requires_password(client: TestClient) -> None:
    headers = signed_in(client)
    response = client.request("DELETE", f"{API}/users/me", headers=headers, json={"password": "yanlis-parola"})
    assert response.status_code == 403  # 401 değil: istemci oturumu yenilemeye çalışmasın
    assert client.get(f"{API}/users/me", headers=headers).status_code == 200


def test_delete_removes_account_immediately_and_ends_sessions(
    client: TestClient, db_sessionmaker: sessionmaker[Session]
) -> None:
    register(client)
    tokens = login(client)
    headers = bearer(tokens["access_token"])
    assert client.request("DELETE", f"{API}/users/me", headers=headers, json={"password": PASSWORD}).status_code == 204

    assert client.get(f"{API}/users/me", headers=headers).status_code == 401
    assert client.post(f"{API}/auth/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 401
    assert client.post(f"{API}/auth/login", json={"email": EMAIL, "password": PASSWORD}).status_code == 401
    with db_sessionmaker() as s:
        assert s.scalars(select(User)).all() == []
        assert s.scalars(select(RefreshToken)).all() == [] and s.scalars(select(Consent)).all() == []
        log = s.scalar(select(AuditLog).where(AuditLog.action == "account.delete"))
        assert log is not None and log.user_id is None  # kayıt kalır, kişi bağı yok
        assert s.scalars(select(AuditLog).where(AuditLog.user_id.is_not(None))).all() == []  # eski kayıtlar SET NULL
    # E-posta serbest kaldı: aynı adresle yeniden kayıt olunabilir.
    register(client)


def test_purge_removes_accounts_left_by_the_old_30_day_rule(
    client: TestClient, db_sessionmaker: sessionmaker[Session]
) -> None:
    # #214'ten önce silinen hesaplar deleted_at dolu bekliyordu; günlük iş onları bekletmeden siler.
    register(client, email="eski@example.com")
    register(client, email="yeni@example.com")
    now = datetime.now(UTC)
    with db_sessionmaker() as s:
        users = {u.email: u for u in s.scalars(select(User))}
        users["eski@example.com"].deleted_at = now - timedelta(days=1)
        old_id = users["eski@example.com"].id
        s.add(AuditLog(user_id=old_id, action="login"))
        s.commit()

    with db_sessionmaker() as s:
        assert purge_deleted_users(s, now) == 1
    with db_sessionmaker() as s:
        assert {u.email for u in s.scalars(select(User))} == {"yeni@example.com"}
        assert s.scalars(select(Consent).where(Consent.user_id == old_id)).all() == []  # CASCADE
        log = s.scalar(select(AuditLog).where(AuditLog.action == "login"))
        assert log is not None and log.user_id is None  # kayıt kalır, kişi bağı kopar


def test_purge_expired_records_removes_only_expired_tokens_and_old_audit_logs(
    client: TestClient, db_sessionmaker: sessionmaker[Session]
) -> None:
    signed_in(client)  # geçerli bir oturum token'ı
    now = datetime.now(UTC)
    with db_sessionmaker() as s:
        user = s.scalars(select(User)).one()
        s.add(RefreshToken(user_id=user.id, token_hash="eski", expires_at=now - timedelta(minutes=1)))
        # İptal edilmiş ama süresi dolmamış: tekrar kullanım tespiti için kalmalı.
        s.add(RefreshToken(user_id=user.id, token_hash="iptal", expires_at=now + timedelta(days=1), revoked_at=now))
        s.add(
            UserToken(
                user_id=user.id,
                purpose=TokenPurpose.RESET_PASSWORD,
                token_hash="eski",
                expires_at=now - timedelta(hours=1),
            )
        )
        s.add(
            UserToken(
                user_id=user.id,
                purpose=TokenPurpose.RESET_PASSWORD,
                token_hash="yeni",
                expires_at=now + timedelta(hours=1),
                used_at=now,  # kullanılmış ama süresi dolmamış: tek kullanım için kalmalı
            )
        )
        s.add(AuditLog(user_id=user.id, action="eski", created_at=now - timedelta(days=181)))
        s.add(AuditLog(user_id=user.id, action="yeni", created_at=now - timedelta(days=179)))
        s.commit()
        tokens_before = len(s.scalars(select(RefreshToken)).all()) + len(s.scalars(select(UserToken)).all())

    with db_sessionmaker() as s:
        assert purge_expired_records(s, now) == (2, 1)
    with db_sessionmaker() as s:
        assert len(s.scalars(select(RefreshToken)).all()) + len(s.scalars(select(UserToken)).all()) == tokens_before - 2
        assert all(t.expires_at >= now for t in s.scalars(select(RefreshToken)))
        refresh = {t.token_hash for t in s.scalars(select(RefreshToken))}
        assert "eski" not in refresh and "iptal" in refresh
        links = {t.token_hash for t in s.scalars(select(UserToken))}
        assert "eski" not in links and "yeni" in links
        actions = set(s.scalars(select(AuditLog.action)))
        assert "eski" not in actions and "yeni" in actions and "retention.purge" in actions


def add_analysis(db_sessionmaker: sessionmaker[Session], email: str, role: Role) -> None:
    with db_sessionmaker() as s:
        user = s.scalars(select(User).where(User.email == email)).one()
        s.add(Analysis(user_id=user.id, target_role_id=role.id, status=AnalysisStatus.QUEUED, cv_sha256="b" * 64))
        s.commit()


def test_patch_rejects_unknown_fields(client: TestClient) -> None:
    headers = signed_in(client)
    assert client.patch(f"{API}/users/me", headers=headers, json={"email": "x@example.com"}).status_code == 422


def test_export_shows_only_my_data(client: TestClient, role: Role, db_sessionmaker: sessionmaker[Session]) -> None:
    register(client, email="baskasi@example.com")
    add_analysis(db_sessionmaker, "baskasi@example.com", role)
    headers = signed_in(client)
    data = client.get(f"{API}/users/me/export", headers=headers).json()
    assert data["analyses"] == [] and len(data["consents"]) == 3 and len(data["sessions"]) == 1
    assert [a["action"] for a in data["activity"]] == []  # dışa aktarma kaydı, bu yanıt üretildikten sonra yazılır
    assert len(client.get(f"{API}/users/me/consents", headers=headers).json()) == 3


def test_after_delete_nothing_identifying_remains_and_old_token_cannot_write(
    client: TestClient, role: Role, db_sessionmaker: sessionmaker[Session]
) -> None:
    headers = signed_in(client)
    add_analysis(db_sessionmaker, EMAIL, role)
    assert client.request("DELETE", f"{API}/users/me", headers=headers, json={"password": PASSWORD}).status_code == 204

    assert client.patch(f"{API}/users/me", headers=headers, json={"full_name": "Geri"}).status_code == 401
    new = {"consents": [{"consent_type": "kvkk_aydinlatma", "version": "2027-01"}]}
    assert client.post(f"{API}/users/me/consents", headers=headers, json=new).status_code == 401
    with db_sessionmaker() as s:
        assert s.scalars(select(RefreshToken)).all() == []
        assert s.scalars(select(Analysis)).all() == []
        assert s.scalars(select(Consent)).all() == []  # yeni rıza eklenmedi, eskiler CASCADE ile gitti


def test_wrong_password_on_delete_is_audited(client: TestClient, db_sessionmaker: sessionmaker[Session]) -> None:
    headers = signed_in(client)
    client.request("DELETE", f"{API}/users/me", headers=headers, json={"password": "x"})
    with db_sessionmaker() as s:
        assert s.scalar(select(AuditLog.action).where(AuditLog.action == "account.delete_failed"))


def test_delete_cascades_to_analyses_and_sessions(
    client: TestClient, role: Role, db_sessionmaker: sessionmaker[Session]
) -> None:
    headers = signed_in(client)
    add_analysis(db_sessionmaker, EMAIL, role)
    client.request("DELETE", f"{API}/users/me", headers=headers, json={"password": PASSWORD})
    with db_sessionmaker() as s:
        assert purge_deleted_users(s) == 0  # bekleyen bir şey kalmadı
    with db_sessionmaker() as s:
        assert s.scalars(select(User)).all() == []
        assert s.scalars(select(Analysis)).all() == [] and s.scalars(select(RefreshToken)).all() == []


def test_write_after_concurrent_account_delete_is_401(
    client: TestClient, db_sessionmaker: sessionmaker[Session]
) -> None:
    """İstek kullanıcıyı yükledikten sonra hesap başka bir istekle silinirse yazma 401 döner, 500 değil (#214)."""
    register(client)
    with db_sessionmaker() as s:
        user = s.scalars(select(User)).one()
        with db_sessionmaker() as other:
            other.execute(delete(User).where(User.id == user.id))
            other.commit()
        changes = ProfileChanges(full_name="Yeni Ad", target_role_id=None, fields=frozenset({"full_name"}))
        with pytest.raises(UserError) as exc:
            UserService(s, get_settings()).update_profile(user, changes)
    assert exc.value.status == 401
