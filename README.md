# Finance API

FastAPI və SQLite (ORM-siz, `aiosqlite` + əl ilə yazılmış SQL) ilə şəxsi maliyyə qeydlərini (gəlir və xərc) saxlayan kiçik REST API.

## Quraşdırma və işə salma

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Swagger sənədləri: http://127.0.0.1:8000/docs

## Mühit dəyişənləri

| Dəyişən     | Default              | Təsvir                         |
|-------------|----------------------|--------------------------------|
| `API_TOKEN` | `secret-token-123`   | `X-Token` başlığı üçün token   |
| `DB_PATH`   | `finance.db`         | SQLite fayl yolu               |

## Endpointlər (hamısı `X-Token` tələb edir)

| Metod  | Yol             | Cavab                                   |
|--------|-----------------|-----------------------------------------|
| POST   | `/records`      | 201 + yaradılmış qeyd (id ilə)          |
| GET    | `/records`      | 200 + JSON massiv (boş ola bilər)       |
| GET    | `/records/{id}` | 200 + qeyd                              |
| DELETE | `/records/{id}` | 200 + təsdiq mesajı                     |

Xəta kodları: `401` (token yoxdur/səhvdir), `422` (validasiya xətası), `404` (qeyd tapılmadı).

## Nümunə

```bash
curl -X POST http://127.0.0.1:8000/records \
  -H "X-Token: secret-token-123" -H "Content-Type: application/json" \
  -d '{"title":"Weekly groceries","amount":45.50,"type":"expense","date":"2026-12-15","category":"food"}'

curl http://127.0.0.1:8000/records -H "X-Token: secret-token-123"
curl -X DELETE http://127.0.0.1:8000/records/1 -H "X-Token: secret-token-123"
```

## Struktur

```
finance_api/
├── main.py         # app, lifespan (cədvəl yaradılması), logging middleware, router qeydiyyatı
├── database.py     # aiosqlite bağlantısı, CREATE TABLE, parametrli SQL funksiyaları
├── schemas.py      # RecordCreate, RecordResponse (Pydantic)
├── auth.py         # X-Token yoxlayan dependency
├── routers/records.py  # 4 endpoint
├── test_api.py     # pytest testləri
└── requirements.txt
```

## Dizayn qərarları

- **Autentifikasiya** FastAPI dependency kimi yazılıb və router səviyyəsində tətbiq olunur, beləliklə bütün endpointlər qorunur. Müqayisə `secrets.compare_digest` ilə aparılır (timing hücumlarından qorunmaq üçün).
- **Parametrli sorğular**: bütün SQL-də `?` yer tutucuları istifadə olunur, f-string yoxdur, SQL injection mümkün deyil.
- **Tarix** SQLite-da `YYYY-MM-DD` mətni kimi saxlanılır və Pydantic onu yenidən `date` tipinə çevirir.
- **Loglama middleware** hər sorğu üçün metod, yol, status kodu və müddəti (ms) çap edir.
- Autentifikasiya body validasiyasından əvvəl işləyir: tokensiz sorğu həmişə `401` alır.

## Testlər

```bash
pytest -q
```
