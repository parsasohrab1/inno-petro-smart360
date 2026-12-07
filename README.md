# PetroMind 360

**پلتفرم جامع هوشمندسازی، پایش و بهینه‌سازی عملیات پتروشیمی** — محصول پتروپالاتوس.

## ماژول‌ها
PetroWater AI، PetroQuality AI، PetroSecure AI، PetroTwin، PetroOptimize، PetroMonitor، PetroPlan، PetroMarket و PetroDecision.

## ساختار پروژه
- `backend/` سرویس FastAPI
- `frontend/` رابط وب فارسی RTL
- `app/` API و داشبورد MVP، به‌علاوه API کاتالوگ داده و وضعیت مدل
- `ml/` الگوریتم‌ها و pipeline آموزش
- `data/real/world/` داده عمومی واقعی جهان (ETTh1)
- `data/real/iran/` داده عمومی ایران (World Bank/FAO) و manifest
- `data/synthetic/` داده‌های ساختگی دمو، کاملاً جدا از داده واقعی
- `data/DATA_CATALOG.md` ثبت منبع، مجوز، دامنه و کاربرد هر مجموعه‌داده
- `models/real/` خروجی مدل‌های آموزش‌دیده و معیارهای ارزیابی
- `docs/` BRS، SRS، معماری، دفاع فنی، پایلوت و راهبرد داده واقعی
- `tests/` تست‌های API، داده و ML

## اجرا
`pip install -r requirements.txt`
`uvicorn backend.main:app --reload`
سپس `http://127.0.0.1:8000` را باز کنید.

## داده‌های واقعی و آموزش
- ETTh1، داده واقعی ساعتی دو ایستگاه ترانسفورماتور برق، در `data/real/world/ett/ETTh1.csv` دریافت و بدون تغییر ذخیره شده است. مجوز upstream: CC BY-ND 4.0.
- داده ایران: ۱۶۲ ردیف از سه شاخص ملی آب و ارزش افزوده صنعت از World Bank API دریافت شده است. داده‌ها در `data/real/iran/worldbank_indicators.csv` هستند؛ سری‌های آب مقادیر تکراری بین سال‌های مجاور دارند و بدون بررسی روش‌شناسی نباید برای آموزش سری زمانی استفاده شوند.
- آموزش مدل benchmark: `python ml/train_ett_forecast.py`
- الگوریتم از تقسیم زمانی 70/15/15 استفاده می‌کند و با baseline تداوم مقایسه می‌شود.
- API کاتالوگ داده: `GET /api/data/catalog`
- API وضعیت مدل و معیارها: `GET /api/ml/status`
- GitHub Actions مدل را آموزش می‌دهد و مدل و metrics را به‌صورت artifact با نام `petromind360-ett-real-data-model` منتشر می‌کند.
- برای تازه‌سازی آمار ایران، workflow با نام **Acquire Iran public indicators** را اجرا کنید.

## محدودیت اعتبار صنعتی
ETTh1 داده واقعی تجهیزات پتروشیمی نیست؛ صرفاً benchmark انتقال‌پذیری روش‌های پیش‌بینی سری زمانی است. مدل آن برای کنترل یا تصمیم بهره‌برداری مجتمع پتروشیمی معتبر نیست. داده ملی ایران نیز برای کالیبراسیون مدل فرایندی کارخانه کافی نیست. برای اعتبارسنجی صنعتی باید داده‌های واقعی و مجاز سایت (Historian، آزمایشگاه، رخداد تعمیرات، وضعیت تجهیزات و شرایط عملیاتی) دریافت، پاک‌سازی، هم‌زمان‌سازی و روی دوره مستقل ارزیابی شوند. داده‌های SWaT/WADI نیز نیازمند درخواست رسمی دسترسی‌اند.

## امنیت
داده محرمانه کارخانه، خروجی Historian، اطلاعات شخصی و اسرار دسترسی نباید در Git قرار گیرند. اتصال آتی فقط از gateway/DMZ تأییدشده و به‌صورت read-only خواهد بود. این نسخه هیچ فرمانی به PLC/DCS/SIS نمی‌فرستد.

## وضعیت
این نسخه شامل MVP نمایشی، داده عمومی واقعی جهان و ایران، pipeline آموزش، endpointهای provenance و کاندیدای benchmark آموزش‌دیده است اما به‌دلیل شکست دروازه validation نسبت به baseline، فعلاً promotion نشده و برای استقرار توصیه نمی‌شود. داده عملیاتی واقعی مجتمع‌های پتروشیمی، مدل اختصاصی سایت، احراز هویت production، پایگاه داده عملیاتی، اتصال زنده OT و twin کالیبره‌شده هنوز تکمیل/اعتبارسنجی نشده‌اند.

## تست
`pytest -q`


## Engineering baseline added (2026-12-07)

The repository now includes a production-platform blueprint, customer data onboarding pack, tenant/site telemetry contract, customer dataset manifest and tag-dictionary templates, and a production-like PostgreSQL deployment profile. The TUM acquisition script now discovers the ZIP file and checksum from live Zenodo metadata, verifies the source checksum and archive paths, writes a provenance manifest with SHA-256, and publishes the extracted dataset atomically. Unit tests cover archive selection, checksum validation and path traversal.

Important: these additions are an engineering foundation, not evidence that production authentication/RBAC, PostgreSQL runtime persistence, live historian connectivity, site-calibrated models or customer acceptance have already been implemented. The product remains advisory/read-only. Run CI and the acquisition workflow and review their artifacts before changing the maturity rating.


## Platform foundation implementation

The first tenant-scoped API slice is documented in [Platform Foundation Implementation](docs/PLATFORM_FOUNDATION_IMPLEMENTATION.md). It adds OIDC/JWKS authentication, role and tenant/site authorization, SQLAlchemy persistence, Alembic migrations, a first DVR validation/ingestion workflow and append-only PostgreSQL audit protection. This is an engineering increment; customer identity integration, a production database deployment, full industrial DVR and live Historian connectivity remain release gates.


## Read-only Historian + advanced DVR

Prepared datasets now include a deterministic synthetic process-style time series and the repository-pinned public-real ETTh1 benchmark. Both can be read through authenticated, tenant/site-scoped endpoints and passed through the advanced DVR gate. Provenance remains explicit (synthetic vs public_real vs customer_real). ETTh1 is transformer telemetry, not petrochemical process data. See [Historian + DVR integration](docs/HISTORIAN_DVR_INTEGRATION.md) for endpoints, tag-rule examples, data boundaries and production OT integration requirements.
