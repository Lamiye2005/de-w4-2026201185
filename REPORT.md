# Həftə 4 — Hesabat (ID 2026201185)

## 1. Mühit və API

- Şəhər: **Bakı**, sensor sayı: **4** (`S01-1` … `S01-4`).
- Bir günün datası: 4 sensor × 24 saat = **96 sətir**, `per_page=20` ilə **5 səhifə** (20+20+20+20+16). 6-cı səhifə boşdur (`"items": []`) və generator orada dayanır.
- 40 sınaq sorğusunda (`curl`) nəticə: 32 × `200`, 7 × `503`, 1 × `429` (≈20% xəta).
- İşlənən dövr: **2026-11-01 – 2026-11-07** (Airflow backfill, 7 run, hamısı `success`).

## 2. Log əsasında rəqəmlər

Mənbə: `logs/pipeline.log`, `src/report_stats.py` ilə hesablanıb.

| Göstərici | Dəyər |
|---|---|
| Cəmi HTTP sorğusu | 94 |
| Status 200 | 80 |
| Status 429 | 2 |
| Status 503 | 12 |
| Təkrar cəhd (`RETRY` sətirləri) | 15 |
| Ən uzun tək gözləmə | 2.83 san |
| Cəmi gözləmə | 25.4 san |

Qeydlər:

- Log faylı **bütün** işə salmaları əhatə edir: Windows-da əl ilə testlər, `airflow dags test`, backfill run-ları və Airflow-un yaratdığı planlı run (2026-12-19).
- 429 + 503 = 14 xəta var, `RETRY` sətirləri isə 15-dir. Backfill run-ları paralel işlədiyi üçün (hamısı eyni saniyədə başlayıb) eyni log faylına eyni anda yazılıb, ona görə bir HTTP sətrinin itməsi ehtimalı var. Bu fərq nəticələrə təsir etmir.

## 3. Gold nəticəsi

- `gold_daily_sensor` cədvəlində **28 sətir** (4 sensor × 7 gün), **7 fərqli gün**. Açar: `(sensor, day)`.
- PM2.5 həddini (35) ən çox aşan: **8 saat**, üç cütlük bərabərdir. Daha yüksək `max_pm25` ilə:

| Sensor | Gün | PM2.5 > 35 olan saat | Maksimum PM2.5 |
|---|---|---|---|
| S01-2 | 2026-11-07 | 8 | 48.8 |
| S01-4 | 2026-11-05 | 8 | 46.0 |
| S01-3 | 2026-11-06 | 8 | 44.0 |

Bərabərlikdə ən yüksək maksimum PM2.5-ə görə **S01-2, 2026-11-07** birinci sıradadır.

## 4. İdempotentlik sübutu

- Eyni gün (2026-11-03) pipeline-ı iki dəfə işlətdim: birinci run `COUNT evvel=0 sonra=4`, ikinci run `COUNT evvel=4 sonra=4`. Say dəyişmədi (`screenshots/03_idempotent.png`).
- Airflow-da 2026-11-03 əvvəl `dags test` ilə yüklənmişdi, sonra backfill onu yenidən işlədi. Backfill-dən sonra gold-da yenə 28 sətir qaldı.

## 5. Airflow

- DAG: `week4_2026201185`, 3 task (`extract_task → transform_task → load_task`), `@daily`, `catchup=False`, `retries=3`, `max_active_runs=1`. Tarix `ds` ilə ötürülür, `datetime.now()` istifadə olunmur.
- Backfill 2026-11-01 – 2026-11-07: 7 run, hamısı `success`.
- DAG-ı aktivləşdirəndə Airflow cari gün (2026-12-19) üçün planlı run yaratdı. Bu gün tapşırıq dövrünə daxil deyil, ona görə həmin 4 sətir gold-dan silindi və DAG pauzaya alındı.
- 2026-11-03 üçün əvvəlki `dags test` run-ı mövcud olduğundan backfill onu atladı. Həmin manual run-ı silib bu günü yenidən backfill etdim ki, 7 backfill run olsun.

## 6. Maraqlı məsləhətlər (sınadıqlarım)

1. **`curl -i`**: cavabın status kodunu və `Retry-After: 2` başlığını göstərir, ona görə retry kodunda 429 üçün başlıq dəyəri ilə gözləməyi seçdim.
2. **`mock_api_w4.py` kodunu oxumaq**: xəta ehtimalının ID-dən asılı olduğunu (`FAIL = 0.15 + (SID % 10)/100`) və səhifələmənin yalnız `page`/`per_page` ilə işlədiyini gördüm.
3. **`airflow dags test week4_2026201185 2026-11-03`**: bir run-ı UI olmadan terminalda icra edir, xətanı çox tez tapmağa kömək etdi.

## 7. Qarşılaşdığım problemlər

- DuckDB-də `fetchone()` nəticəni tam bağlamadığı üçün növbəti `register` xəta verdi, `fetchall()[0][0]` ilə düzəltdim.
- Airflow Windows-da birbaşa işləmir, ona görə WSL2 + Ubuntu quraşdırıb `pip` ilə (Python 3.12) qurdum.
