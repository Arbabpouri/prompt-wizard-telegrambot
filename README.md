🌐 **English** · [فارسی](README.fa.md)

# Prompt Wizard Telegram Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telethon-1.42%2B-26A5E4?logo=telegram&logoColor=white)](https://docs.telethon.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-SQLAlchemy%202.0-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-ARQ%20Worker-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An asynchronous Telegram bot built with **Telethon** for organizing, publishing, and distributing AI image prompts via interactive channel banners and deep links, featuring an admin management panel, forced channel membership verification, referral tracking, Redis FSM caching, and ARQ background workers.

---

## Features

- **Prompt Management & Deep-Link Distribution**
  - Multi-step admin wizard to create prompts with an example image, title, and one or more sub-prompts (button label + prompt text).
  - Generates rich banner posts with inline deep-link buttons (`https://t.me/<bot_username>/?start=prompt_<uid>`) and publishes them to target Telegram channels.
  - Users tapping a banner button receive the prompt inside a copyable `<pre>` block ready for ChatGPT or Gemini.
  - Inspect full prompts by Prompt UID, inspect individual sub-prompts by Metadata UID, or delete a prompt along with its metadata and local image file.
- **Forced Channel Membership**
  - Add required channels by forwarding a message from any channel where the bot is an admin, and remove them via inline buttons.
  - Middleware verifies membership on incoming messages and callback queries via Telegram's `GetParticipantRequest`, caching status in Redis.
  - Channel `ChatAction` listener revokes cached access and notifies users if they leave or are kicked from a required channel.
- **User, Balance & Admin Management**
  - Search users by Telegram ID, ban or unban accounts, and inspect user balances and permissions.
  - Increase or decrease an individual user's balance or apply bulk balance updates to all users with background notifications.
  - View, add, and remove administrators (with owner deletion protection via `OWNER_USER_ID`).
- **Referral & Bonus Settings**
  - Tracks referrals through `/start <referral_code>` deep links and awards referral bonuses to inviters once channel checks pass.
  - Configure start and referral bonus values directly from the admin settings menu.
- **Broadcasting & Async Task Queue**
  - Send (copy without forward header) or forward messages to a single user or all users via **ARQ** background workers (`send_message_to_user`, `forward_message_to_user`).
- **Dashboard Statistics**
  - Live counts for total users, users joined today / last 7 days / last 30 days, admins, banned users, and locked channels.
- **Multilingual Support (i18n)**
  - `gettext` + Babel translation pipeline supporting Persian (`fa`, default) and English (`en`).

---

## Tech Stack

- **Bot Framework:** [Telethon](https://docs.telethon.dev/) (`>=1.42.0`)
- **Language & Package Manager:** Python (`>=3.10`, `3.13` in Docker), [uv](https://docs.astral.sh/uv/)
- **Database & Migrations:** PostgreSQL (`asyncpg`), SQLAlchemy (`>=2.0.46`), Alembic (`>=1.18.3`)
- **Cache, FSM & Queue:** Redis (`>=7.1.0`), ARQ (`>=0.25.0`)
- **Configuration & Serialization:** Pydantic v2, `pydantic-settings`, `orjson`, `shortuuid`
- **Localization:** Babel (`>=2.18.0`) & `gettext`
- **Deployment:** Docker & Docker Compose

> **Note:** `beanie` and `MONGO_DSN` are included as optional database configuration in `pyproject.toml` and `app/core/settings.py`; the implemented data models in `app/infrastructure/db/models/sql/` use PostgreSQL via SQLAlchemy.

---

## Project Structure

```text
prompt-wizard-telegrambot/
├── alembic/                   # Alembic migration environment and version scripts
├── app/
│   ├── bot/
│   │   ├── handlers/          # Admin, client, channel, middleware, and navigation handlers
│   │   ├── keyboards/         # Reply and inline keyboard builders + command constants
│   │   ├── utils/             # Event filtering utilities (set_filter)
│   │   └── entrypoint.py      # Bot startup, default DB seeding, and polling loop
│   ├── constants/             # Shared translatable UI texts and messages
│   ├── core/                  # Pydantic settings, FSM states, and i18n context manager
│   ├── infrastructure/        # PostgreSQL, Redis, logger, and Telethon client factories
│   ├── repositories/          # SQL and Redis FSM data-access repositories
│   ├── schemas/               # Pydantic domain models
│   ├── services/              # Business logic layer (users, prompts, channels, settings)
│   └── workers/               # ARQ worker entrypoint, Redis pool, and background tasks
├── locales/                   # Babel .pot template and en/fa .po/.mo translations
├── scripts/
│   ├── alembic/               # CLI wrappers for alembic_revision and alembic_upgrade
│   └── i18n/                  # CLI wrappers for Babel extract/update/compile/new_locale
├── .env.example               # Example environment variables
├── alembic.ini                # Alembic configuration
├── babel.cfg                  # Babel extraction configuration
├── docker-compose.yml         # Multi-container setup (postgres, redis, migrate, bot, worker)
├── Dockerfile                 # Multi-stage Python 3.13 + uv image
├── LICENSE                    # MIT License
└── pyproject.toml             # Dependencies and project script entrypoints
```

---

## Getting Started

### Prerequisites

- **Python 3.10+** (or Docker & Docker Compose)
- **PostgreSQL** and **Redis** (included automatically in `docker-compose.yml`)
- Telegram **API ID**, **API Hash** (from [my.telegram.org](https://my.telegram.org)), and **Bot Token** (from [@BotFather](https://t.me/BotFather))

### Option 1: Docker Compose (Recommended)

1. **Clone the repository and configure environment variables:**

   ```bash
   git clone https://github.com/Arbabpouri/prompt-wizard-telegrambot.git
   cd prompt-wizard-telegrambot
   cp .env.example .env
   ```

2. **Edit `.env`** with your Telegram credentials, DSNs, and `docker-compose.yml` service variables (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `REDIS_PASSWORD`, `IMAGES_PATH`, `SESSION_PATH`, etc.).

3. **Build and start all services:**

   ```bash
   docker compose up -d --build
   ```

   This starts `postgres`, `redis`, runs `migrate` (`alembic_upgrade`), and launches both `bot` and `worker`.

### Option 2: Local Setup with `uv`

1. **Clone the repository and install dependencies:**

   ```bash
   git clone https://github.com/Arbabpouri/prompt-wizard-telegrambot.git
   cd prompt-wizard-telegrambot
   uv sync
   ```

2. **Create and configure `.env`:**

   ```bash
   cp .env.example .env
   ```

   Ensure `I18N_PATH=locales` (matching the `locales/` directory at the repository root) and set valid `POSTGRES_DSN`, `REDIS_DSN`, `REDIS_WORKER_DSN`, `SESSION_PATH`, `IMAGES_PATH`, `API_ID`, `API_HASH`, `BOT_TOKEN`, `OWNER_USER_ID`, and `PROMPT_CHANNEL`.

3. **Compile translation catalogs:**

   ```bash
   uv run i18n_compile
   ```

4. **Apply database migrations:**

   ```bash
   uv run alembic_upgrade
   ```

5. **Run the bot and background worker (in separate terminals):**

   ```bash
   uv run bot
   ```

   ```bash
   uv run worker
   ```

---

## Configuration

Environment variables are loaded from `.env` via `app/core/settings.py` (and `app/workers/entrypoint.py`):

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `SESSION_PATH` | Yes | — | Directory for storing Telethon `.session` files |
| `BOT_SESSION_NAME` | Yes | — | Session file name for the bot client |
| `WORKER_SESSION_NAME` | No | `worker` | Session file name for the ARQ worker client |
| `API_ID` | Yes | — | Telegram API ID |
| `API_HASH` | Yes | — | Telegram API Hash |
| `BOT_TOKEN` | Yes | — | Telegram Bot Token |
| `POSTGRES_DSN` | Yes* | `None` | Async PostgreSQL DSN (`postgresql+asyncpg://...`) |
| `MONGO_DSN` | No* | `None` | Optional MongoDB DSN (*at least one of `POSTGRES_DSN` or `MONGO_DSN` is required*) |
| `REDIS_DSN` | Yes | — | Redis DSN for FSM state and membership caching |
| `REDIS_WORKER_DSN` | Yes | — | Redis DSN used by the ARQ task queue |
| `IMAGES_PATH` | No | `static/images` | Directory where prompt example images are saved |
| `ENVIRONMENT` | No | `development` | Application environment name |
| `LOG_LEVEL` | No | `DEBUG` | Logging verbosity level |
| `OWNER_USER_ID` | Yes | — | Telegram user ID of the bot owner (cannot be removed as admin) |
| `ADMINS` | No | `[]` | Comma-separated Telegram user IDs initialized as admins on startup |
| `SUPPORT_CHAT` | No | `None` | Optional Telegram chat ID for support/logging |
| `I18N_PATH` | No | `locales` | Path to compiled translation files (`locales` in Docker/code) |
| `DEFAULT_LANG` | No | `fa` | Default language code (`fa` or `en`) |
| `LANGUAGES` | No | `fa` | Comma-separated supported languages (e.g. `fa,en`) |
| `PROMPT_CHANNEL` | Yes | — | Channel username (without `@`) shown in prompt banners |
| `DEFAULT_REFERRAL_BONUS` | No | `5` | Initial referral bonus seeded into database settings |
| `DEFAULT_START_BONUS` | No | `10` | Initial start bonus seeded into database settings |

> **Docker Compose variables:** `docker-compose.yml` also reads `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, and `REDIS_PASSWORD` from `.env` for database container setup and healthchecks.

---

## Usage

### Bot Commands

| Command | Access | Description |
| --- | --- | --- |
| `/start` | All users | Opens the user dashboard (also processes `/start <referral_code>` and `/start prompt_<uid>` deep links) |
| `/admin` | Admins only | Opens the interactive Admin Panel (Stats, Admins, Users, Channels, Broadcast, Settings, Prompts) |

### CLI Scripts (`pyproject.toml`)

```bash
uv run bot                  # Start the Telegram bot
uv run worker               # Start the ARQ background worker
uv run alembic_upgrade      # Upgrade database schema to head
uv run alembic_revision     # Autogenerate a new Alembic migration
uv run i18n_extract         # Extract translatable strings to locales/messages.pot
uv run i18n_update          # Update existing .po translation files
uv run i18n_compile         # Compile .po files to binary .mo catalogs
uv run i18n_new_locale      # Initialize a new locale directory
```

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
