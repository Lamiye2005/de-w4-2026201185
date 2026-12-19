# Həftə 4 — Qərar jurnalı (ID 2026201185)

## Qərar 1. Retry sayı və gecikmə

- **Seçdim:** `MAX_TRIES=6`, `BASE_DELAY=1` san, gecikmə eksponensialdır (1, 2, 4, 8, 16 san) və hər gözləməyə `random.uniform(0, 1)` jitter əlavə olunur. 429 cavabında `Retry-After` başlığındakı dəyər istifadə olunur. Timeout 10 san. Hər iki dəyər mühit dəyişəni ilə dəyişdirilir (`MAX_TRIES`, `BASE_DELAY`).
- **Rədd etdim:** sabit gecikmə (`sleep(2)`) və 3 cəhd.
- **Səbəb:** API-nin xəta ehtimalı ≈20%-dir. 3 cəhd ilə ardıcıl üç xəta ehtimalı kiçik olsa da, bir günün 6 sorğusunda pipeline-ın düşməsi riski artır. 6 cəhd ilə bu risk çox azalır. Sabit gecikmə isə çoxlu klientin eyni anda təkrar sorğu göndərməsinə səbəb olur, jitter bunu dağıdır. 400/404 kimi xətalarda isə təkrarlamıram, çünki kömək etməz.

## Qərar 2. İdempotentlik üsulu

- **Seçdim:** gold cədvəlinə `INSERT ... ON CONFLICT (sensor, day) DO UPDATE` (upsert), açar `PRIMARY KEY (sensor, day)`. Silver tərəfdə partisiya overwrite (`silver/<gün>/readings.parquet` atomik əvəz olunur).
- **Rədd etdim:** `INSERT INTO` (append) və `DELETE + INSERT`.
- **Səbəb:** append iki işə salmada iki qat data yaradır. `DELETE + INSERT` bir tranzaksiya tələb edir və araya xəta girsə, partisiya boş qala bilər. Upsert tək əməliyyatdır, təkrar işə salma `COUNT(*)`-u dəyişmir, bunu iki run ilə (`evvel=0 sonra=4`, sonra `evvel=4 sonra=4`) sübut etdim.

## Qərar 3. Partisiyalama

- **Seçdim:** gün üzrə partisiya. Bronze: `bronze/<gün>/page_<n>.json`, silver: `silver/<gün>/readings.parquet`. Hər run yalnız öz gününü emal edir (`day` parametri, Airflow-da `ds`).
- **Rədd etdim:** bütün tarixçəni bir faylda saxlamaq və watermark ilə inkremental yükləmə.
- **Səbəb:** API `date` parametri ilə işləyir, yəni təbii partisiya gündür. Bir günü yenidən emal etmək yalnız o günün qovluğuna toxunur, bu isə backfill-i təhlükəsiz edir. Watermark API-də `updated_at` sütunu olmadığı üçün tətbiq olunmur.

## Qərar 4. Hədəf və orkestrasiya mühiti

- **Seçdim:** hədəf olaraq **DuckDB** (`ON CONFLICT` dəstəkləyir, quraşdırma tələb etmir). Airflow isə **WSL2 + Ubuntu** daxilində `pip` ilə quraşdırıldı (Python 3.12, `uv`). DuckDB faylı Linux tərəfində saxlanır (`~/w4-data/gold.duckdb`).
- **Rədd etdim:** PostgreSQL və Docker (`docker-compose`).
- **Səbəb:** Docker kompüterdə quraşdırılmamışdı, Docker Desktop da WSL2 tələb edir, ona görə birbaşa WSL2 daha yüngül oldu. PostgreSQL ayrıca server tələb edir, bu tapşırıq üçün artıqdır. DuckDB faylını `/mnt/c` altında yox, Linux fayl sistemində saxladım ki, fayl kilidi problemi olmasın.
