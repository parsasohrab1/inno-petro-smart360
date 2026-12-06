# PetroMind 360

**پلتفرم جامع هوشمندسازی، پایش و بهینه‌سازی عملیات پتروشیمی** — محصول پتروپالاتوس.

## ماژول‌ها
PetroWater AI، PetroQuality AI، PetroSecure AI، PetroTwin، PetroOptimize، PetroMonitor، PetroPlan، PetroMarket و PetroDecision.

## ساختار پروژه
- `backend/` سرویس FastAPI
- `frontend/` رابط وب فارسی RTL
- `app/` پیاده‌سازی فعلی API و داشبورد MVP
- `src/` مدل‌ها و منطق دامنه مشترک
- `data/synthetic/` داده‌های ساختگی دمو
- `data/real/` محل مستندسازی داده واقعی مجاز؛ عمداً بدون داده کارخانه
- `data/schemas/` قراردادهای داده
- `infrastructure/` Docker و تنظیمات اجرا
- `docs/` BRS، SRS، معماری، دفاع فنی و پایلوت
- `catalog/` کاتالوگ محصول
- `tests/` تست‌ها

## اجرا
`pip install -r requirements.txt` سپس `uvicorn backend.main:app --reload` و بازکردن `http://127.0.0.1:8000`.

## داده و امنیت
تمام مقادیر موجود در دمو مصنوعی‌اند و با `synthetic_demo` مشخص می‌شوند. داده واقعی سایت هنوز دریافت یا متصل نشده است. داده‌های محرمانه، خروجی Historian، اطلاعات شخصی و اسرار دسترسی نباید در Git قرار گیرند. اتصال آتی فقط از مسیر gateway/DMZ تأییدشده و به‌صورت read-only خواهد بود. این نسخه هیچ فرمانی به PLC/DCS/SIS نمی‌فرستد.

## وضعیت
این مخزن شامل MVP نمایشی منتقل‌شده و پوسته full-stack است؛ احراز هویت production، پایگاه داده عملیاتی، اتصال زنده OT، مدل‌های آموزش‌دیده روی داده واقعی و twin کالیبره‌شده هنوز تکمیل/اعتبارسنجی نشده‌اند.

## تست
`pytest -q`
