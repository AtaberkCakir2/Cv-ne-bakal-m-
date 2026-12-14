-- Geri bildirim dışa aktarımı (T-086). Salt okunur; sadece SELECT.
-- Her satır bir JSON nesnesi: puan, yorum, pozisyon, model/prompt, uyum puanı, yetkinlikler ve öneriler.
-- Kullanıcı kimliği, analiz kimliği, CV hash'i ve e-posta ALINMAZ. Yorum serbest metindir: dosyayı commit'lemeyin,
-- `ai/eval/feedback/veri/` altına koyun (.gitignore'da); rapor betiği yorumu maskeleyerek yazar.
--
--   psql "$DATABASE_URL" -At -f ai/eval/feedback/export.sql -o ai/eval/feedback/veri/feedback.jsonl
SELECT json_build_object(
    'rating', f.rating,
    'comment', f.comment,
    'feedback_at', f.created_at,
    'role', r.slug,
    'model', a.model_name,
    'prompt_version', a.prompt_version,
    'match_score', a.match_score,
    'error_code', a.error_code,
    'duration_ms', a.duration_ms,
    'present', (
        SELECT coalesce(json_agg(json_build_object('skill', s.canonical_name, 'level', x.level,
                                                   'confidence', x.confidence) ORDER BY s.canonical_name), '[]')
        FROM analysis_skills x JOIN skills s ON s.id = x.skill_id
        WHERE x.analysis_id = a.id AND x.kind = 'present'
    ),
    'unverified', (
        SELECT coalesce(json_agg(json_build_object('skill', u.name, 'level', u.level) ORDER BY u.name), '[]')
        FROM analysis_unverified_skills u
        WHERE u.analysis_id = a.id
    ),
    'missing', (
        SELECT coalesce(json_agg(json_build_object('skill', s.canonical_name, 'demand_ratio', x.demand_ratio,
                                                   'priority', x.priority) ORDER BY x.priority), '[]')
        FROM analysis_skills x JOIN skills s ON s.id = x.skill_id
        WHERE x.analysis_id = a.id AND x.kind = 'missing'
    ),
    'recommendations', (
        SELECT coalesce(json_agg(json_build_object('skill', s.canonical_name, 'rank', rc.rank, 'title', rs.title,
                                                   'url', rs.url, 'provider', rs.provider, 'language', rs.language,
                                                   'level', rs.level) ORDER BY rc.rank), '[]')
        FROM analysis_recommendations rc
        JOIN resources rs ON rs.id = rc.resource_id
        JOIN skills s ON s.id = rc.skill_id
        WHERE rc.analysis_id = a.id
    )
)
FROM feedback f
JOIN analyses a ON a.id = f.analysis_id
JOIN roles r ON r.id = a.target_role_id
WHERE a.deleted_at IS NULL
ORDER BY f.created_at;
