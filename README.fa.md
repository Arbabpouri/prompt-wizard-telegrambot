🌐 [English](README.md) · **فارسی**

# ربات تلگرام Prompt Wizard

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telethon-1.42%2B-26A5E4?logo=telegram&logoColor=white)](https://docs.telethon.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-SQLAlchemy%202.0-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-ARQ%20Worker-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

یک ربات تلگرام ناهمگام (Async) توسعه‌یافته با **Telethon** برای مدیریت، انتشار و اشتراک‌گذاری پرامپت‌های تصویرسازی هوش مصنوعی از طریق بنرهای کانال و لینک‌های عمیق (Deep Link)، مجهز به پنل مدیریت، قفل عضویت اجباری در کانال‌ها، سیستم زیرمجموعه‌گیری، کش وضعیت در Redis و صف پردازش پس‌زمینه با ARQ.

---

## امکانات

- **مدیریت و اشتراک‌گذاری پرامپت با لینک عمیق**
  - فرآیند چندمرحله‌ای در پنل ادمین برای افزودن پرامپت جدید همراه با تصویر نمونه، عنوان و یک یا چند زیرپرامپت (نام دکمه + متن پرامپت).
  - ساخت بنرهای آماده با دکمه‌های شیشه‌ای لینک عمیق (`https://t.me/<bot_username>/?start=prompt_<uid>`) و ارسال مستقیم به کانال تلگرامی مقصد با شناسه کانال.
  - نمایش متن پرامپت در قالب `<pre>` قابل کپی برای استفاده در ChatGPT یا Gemini هنگام کلیک کاربر روی دکمه بنر.
  - مشاهده جزئیات کامل پرامپت با Prompt UID، مشاهده یک زیرپرامپت با Metadata UID، و حذف کامل پرامپت همراه با زیرپرامپت‌ها و فایل تصویر ذخیره‌شده.
- **عضویت اجباری در کانال‌ها**
  - افزودن کانال‌های قفل‌شده با فوروارد پیام از کانالی که ربات در آن ادمین است، و حذف آن‌ها با دکمه‌های شیشه‌ای.
  - بررسی خودکار عضویت کاربران غیرادمین در میان‌افزار (`GetParticipantRequest`) همراه با کش وضعیت عضویت در Redis.
  - شنودگر رویدادهای کانال (`ChatAction`) برای لغو دسترسی کش‌شده و ارسال هشدار به کاربر در صورت خروج یا اخراج از کانال.
- **مدیریت کاربران، موجودی و ادمین‌ها**
  - جستجوی کاربر با شناسه تلگرام، مسدودسازی (Ban) و رفع مسدودیت (Unban) و مشاهده موجودی و دسترسی‌ها.
  - افزایش یا کاهش موجودی یک کاربر خاص یا اعمال تغییر موجودی روی همه کاربران با ارسال اعلان در پس‌زمینه.
  - مشاهده لیست، افزودن و حذف ادمین‌ها (همراه با محافظت از مالک ربات از طریق `OWNER_USER_ID`).
- **سیستم زیرمجموعه‌گیری و پاداش**
  - ثبت دعوت‌ها از طریق لینک `/start <referral_code>` و واریز پاداش دعوت پس از تأیید عضویت.
  - امکان تغییر میزان پاداش شروع (`start_bonus`) و پاداش زیرمجموعه‌گیری (`referral_bonus`) از پنل تنظیمات ادمین.
- **ارسال همگانی و صف پس‌زمینه**
  - ارسال (بدون نام فرستنده با `drop_author=True`) یا فوروارد پیام به یک کاربر یا تمامی کاربران از طریق ورکرهای **ARQ**.
- **آمار و داشبورد مدیریت**
  - نمایش تعداد کل کاربران، کاربران امروز، ۷ روز گذشته، ۳۰ روز گذشته، تعداد ادمین‌ها، کاربران مسدودشده و کانال‌های قفل‌شده.
- **پشتیبانی دو‌زبانه (i18n)**
  - ترجمه کامل با `gettext` و Babel برای زبان‌های فارسی (`fa` به‌عنوان پیش‌فرض) و انگلیسی (`en`).

---

## پشته فناوری (Tech Stack)

- **فریم‌ورک ربات:** [Telethon](https://docs.telethon.dev/) (`>=1.42.0`)
- **زبان و مدیریت پکیج:** Python (`>=3.10` و نسخه `3.13` در Docker)، [uv](https://docs.astral.sh/uv/)
- **پایگاه داده و مهاجرت‌ها:** PostgreSQL (`asyncpg`)، SQLAlchemy (`>=2.0.46`)، Alembic (`>=1.18.3`)
- **کش، ماشین وضعیت (FSM) و صف وظایف:** Redis (`>=7.1.0`)، ARQ (`>=0.25.0`)
- **تنظیمات و اعتبارسنجی:** Pydantic v2، `pydantic-settings`، `orjson`، `shortuuid`
- **بومی‌سازی:** Babel (`>=2.18.0`) و `gettext`
- **کانتینرسازی:** Docker و Docker Compose

> **نکته:** کتابخانه `beanie` و متغیر `MONGO_DSN` به‌عنوان پیکربندی اختیاری در `pyproject.toml` و `app/core/settings.py` وجود دارند؛ مدل‌های پیاده‌سازی‌شده در `app/infrastructure/db/models/sql/` از PostgreSQL و SQLAlchemy استفاده می‌کنند.

---

## ساختار پروژه

```text
prompt-wizard-telegrambot/
├── alembic/                   # محیط مهاجرت Alembic و اسکریپت‌های نسخه‌بندی دیتابیس
├── app/
│   ├── bot/
│   │   ├── handlers/          # هندلرهای ادمین، کاربر، کانال، میان‌افزار و بازگشت
│   │   ├── keyboards/         # کیبوردهای متنی و شیشه‌ای + ثوابت دستورات
│   │   ├── utils/             # ابزار فیلتر رویدادها (set_filter)
│   │   └── entrypoint.py      # نقطه شروع ربات، مقداردهی اولیه دیتابیس و اجرای کلاینت
│   ├── constants/             # متون و پیام‌های مشترک قابل ترجمه
│   ├── core/                  # تنظیمات Pydantic، وضعیت‌های FSM و مدیریت زبان (i18n)
│   ├── infrastructure/        # اتصال PostgreSQL، Redis، لاگر و کلاینت Telethon
│   ├── repositories/          # لایه دسترسی به داده‌های SQL و کش FSM در Redis
│   ├── schemas/               # مدل‌های دامنه Pydantic
│   ├── services/              # منطق تجاری (کاربران، پرامپت‌ها، کانال‌ها، تنظیمات)
│   └── workers/               # نقطه شروع ورکر ARQ، استخر Redis و تسک‌های ارسال پیام
├── locales/                   # فایل قالب .pot و ترجمه‌های فارسی (fa) و انگلیسی (en)
├── scripts/
│   ├── alembic/               # اسکریپت‌های CLI برای alembic_revision و alembic_upgrade
│   └── i18n/                  # اسکریپت‌های CLI برای استخراج، به‌روزرسانی و کامپایل ترجمه‌ها
├── .env.example               # نمونه فایل متغیرهای محیطی
├── alembic.ini                # پیکربندی Alembic
├── babel.cfg                  # پیکربندی Babel برای استخراج متون
├── docker-compose.yml         # اجرای چندکانتینری (postgres، redis، migrate، bot، worker)
├── Dockerfile                 # ایمیج چندمرحله‌ای Python 3.13 + uv
├── LICENSE                    # مجوز MIT
└── pyproject.toml             # وابستگی‌ها و دستورات اجرایی پروژه
```

---

## راه‌اندازی

### پیش‌نیازها

- **Python 3.10+** (یا Docker و Docker Compose)
- **PostgreSQL** و **Redis** (در `docker-compose.yml` به‌صورت آماده تعریف شده‌اند)
- دریافت **API ID** و **API Hash** از [my.telegram.org](https://my.telegram.org) و **Bot Token** از [@BotFather](https://t.me/BotFather)

### روش اول: اجرای سریع با Docker Compose (پیشنهادی)

1. **کلون کردن مخزن و ساخت فایل `.env`:**

   ```bash
   git clone https://github.com/Arbabpouri/prompt-wizard-telegrambot.git
   cd prompt-wizard-telegrambot
   cp .env.example .env
   ```

2. **ویرایش `.env`** با اطلاعات ربات، آدرس‌های دیتابیس و متغیرهای موردنیاز `docker-compose.yml` شامل `POSTGRES_USER`، `POSTGRES_PASSWORD`، `POSTGRES_DB`، `REDIS_PASSWORD`، `IMAGES_PATH` و `SESSION_PATH`.

3. **ساخت و اجرای سرویس‌ها:**

   ```bash
   docker compose up -d --build
   ```

   با این دستور سرویس‌های `postgres` و `redis` بالا می‌آیند، مهاجرت دیتابیس (`migrate`) اجرا می‌شود و سرویس‌های `bot` و `worker` شروع به کار می‌کنند.

### روش دوم: اجرای محلی با `uv`

1. **کلون کردن مخزن و نصب وابستگی‌ها:**

   ```bash
   git clone https://github.com/Arbabpouri/prompt-wizard-telegrambot.git
   cd prompt-wizard-telegrambot
   uv sync
   ```

2. **ایجاد و تنظیم فایل `.env`:**

   ```bash
   cp .env.example .env
   ```

   دقت کنید که مقدار `I18N_PATH=locales` تنظیم شود و مقادیر `POSTGRES_DSN`، `REDIS_DSN`، `REDIS_WORKER_DSN`، `SESSION_PATH`، `IMAGES_PATH`، `API_ID`، `API_HASH`، `BOT_TOKEN`، `OWNER_USER_ID` و `PROMPT_CHANNEL` به‌درستی وارد شوند.

3. **کامپایل فایل‌های ترجمه:**

   ```bash
   uv run i18n_compile
   ```

4. **اجرای مهاجرت‌های پایگاه داده:**

   ```bash
   uv run alembic_upgrade
   ```

5. **اجرای ربات و ورکر پس‌زمینه (در دو ترمینال مجزا):**

   ```bash
   uv run bot
   ```

   ```bash
   uv run worker
   ```

---

## پیکربندی

متغیرهای محیطی از فایل `.env` توسط `app/core/settings.py` (و `app/workers/entrypoint.py`) خوانده می‌شوند:

| متغیر | الزامی | مقدار پیش‌فرض | توضیح |
| --- | --- | --- | --- |
| `SESSION_PATH` | بله | — | مسیر ذخیره فایل‌های `.session` تلگرام |
| `BOT_SESSION_NAME` | بله | — | نام فایل نشست کلاینت اصلی ربات |
| `WORKER_SESSION_NAME` | خیر | `worker` | نام فایل نشست کلاینت ورکر ARQ |
| `API_ID` | بله | — | شناسه API تلگرام |
| `API_HASH` | بله | — | کلید API Hash تلگرام |
| `BOT_TOKEN` | بله | — | توکن ربات تلگرام |
| `POSTGRES_DSN` | بله* | `None` | رشته اتصال ناهمگام PostgreSQL (`postgresql+asyncpg://...`) |
| `MONGO_DSN` | خیر* | `None` | رشته اتصال اختیاری MongoDB (*حداقل یکی از `POSTGRES_DSN` یا `MONGO_DSN` الزامی است*) |
| `REDIS_DSN` | بله | — | آدرس Redis برای ذخیره وضعیت FSM و کش عضویت |
| `REDIS_WORKER_DSN` | بله | — | آدرس Redis برای صف وظایف ARQ |
| `IMAGES_PATH` | خیر | `static/images` | مسیر ذخیره تصاویر نمونه پرامپت‌ها |
| `ENVIRONMENT` | خیر | `development` | نام محیط اجرا |
| `LOG_LEVEL` | خیر | `DEBUG` | سطح لاگ‌گیری |
| `OWNER_USER_ID` | بله | — | شناسه تلگرام مالک ربات (غیرقابل حذف از لیست ادمین‌ها) |
| `ADMINS` | خیر | `[]` | لیست شناسه‌های تلگرام ادمین‌ها با جداکننده کاما |
| `SUPPORT_CHAT` | خیر | `None` | شناسه چت پشتیبانی یا لاگ (اختیاری) |
| `I18N_PATH` | خیر | `locales` | مسیر پوشه ترجمه‌های کامپایل‌شده (`locales` در کد و Docker) |
| `DEFAULT_LANG` | خیر | `fa` | زبان پیش‌فرض ربات (`fa` یا `en`) |
| `LANGUAGES` | خیر | `fa` | زبان‌های فعال با جداکننده کاما (مثلاً `fa,en`) |
| `PROMPT_CHANNEL` | بله | — | نام کاربری کانال پرامپت (بدون `@`) برای نمایش در بنرها |
| `DEFAULT_REFERRAL_BONUS` | خیر | `5` | مقدار اولیه پاداش دعوت |
| `DEFAULT_START_BONUS` | خیر | `10` | مقدار اولیه پاداش شروع |

> **متغیرهای Docker Compose:** فایل `docker-compose.yml` برای راه‌اندازی و بررسی سلامت کانتینرهای دیتابیس و کش، مقادیر `POSTGRES_USER`، `POSTGRES_PASSWORD`، `POSTGRES_DB` و `REDIS_PASSWORD` را نیز از `.env` می‌خواند.

---

## نحوه استفاده

### دستورات ربات

| دستور | دسترسی | کاربرد |
| --- | --- | --- |
| `/start` | همه کاربران | نمایش پیام خوش‌آمدگویی (همچنین پردازش لینک‌های `/start <referral_code>` و `/start prompt_<uid>`) |
| `/admin` | فقط ادمین‌ها | باز کردن پنل مدیریت (آمار، مدیریت ادمین‌ها، کاربران، کانال‌ها، پیام همگانی، تنظیمات و پرامپت‌ها) |

### دستورات CLI تعریف‌شده در `pyproject.toml`

```bash
uv run bot                  # اجرای ربات تلگرام
uv run worker               # اجرای ورکر پس‌زمینه ARQ
uv run alembic_upgrade      # اعمال مهاجرت‌های دیتابیس تا آخرین نسخه
uv run alembic_revision     # ساخت خودکار فایل مهاجرت جدید Alembic
uv run i18n_extract         # استخراج متون قابل ترجمه به locales/messages.pot
uv run i18n_update          # به‌روزرسانی فایل‌های ترجمه .po
uv run i18n_compile         # کامپایل فایل‌های .po به فرمت باینری .mo
uv run i18n_new_locale      # ساخت پوشه زبان جدید
```

---

## مجوز (License)

این پروژه تحت **مجوز MIT** منتشر شده است — برای جزئیات بیشتر فایل [LICENSE](LICENSE) را ببینید.
