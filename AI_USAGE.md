# Süni intellekt istifadəsi — Həftə 4 (ID 2026201185)

Bu tapşırıqda **Claude** (Anthropic) ilə addım-addım işlədim.

## Harada və necə istifadə etdim

- **Plan və addımlar:** tapşırığı mərhələlərə böldüm (API kəşfi, extract, transform, load, idempotentlik, Airflow, hesabat). Hər addımı özüm işlətdim, nəticəni göndərib növbəti addıma keçdim.
- **Kod:** `src/client.py` (retry, backoff, jitter), `src/extract.py` (səhifələmə generatoru, bronze), `src/transform.py` (silver/gold), `src/load.py` (DuckDB upsert), `src/pipeline.py`, `dags/week4_2026201185.py` və `src/report_stats.py` Claude ilə birlikdə yazılıb. Kodu özüm kompüterdə işlətdim, nəticələri yoxladım.
- **Xəta həlli:** DuckDB-də `fetchone()` xətası, Windows-da Docker olmaması (WSL2 quraşdırılması), Airflow-un əlavə planlı run yaratması kimi problemləri Claude ilə birlikdə həll etdim.
- **Sənədlər:** `REPORT.md`, `DECISIONS.md` və bu fayl Claude ilə hazırlanıb. Rəqəmlər `logs/pipeline.log` və gold cədvəlindən götürülüb.

## Özüm etdiklərim

- Bütün əmrləri öz kompüterimdə (`whoami`, `date` və ID görünən ekran görüntüləri ilə) işlətdim.
- WSL2 / Ubuntu quraşdırdım, Airflow-u qurdum, backfill-i işlətdim, UI ekran görüntülərini götürdüm.
- Git commit-lərini özüm etdim.

## Müdafiəyə hazırlıq

Müdafiədə izah edə bilməliyəm: retry məntiqini (hansı status kodunda niyə təkrar cəhd olunur), jitter-in nə üçün lazım olduğunu, upsert-in idempotentliyi necə təmin etdiyini, bronze/silver/gold qatlarını, `ds` və `datetime.now()` fərqini və backfill-in nə etdiyini.
