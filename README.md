# CheevOS Template

Рабочее пространство для работы с ИИ-агентом — **Codex** или **Claude Code**. Внутри — правила для агента, примеры проектов и больше 40 скиллов «из коробки»: вики знаний, тексты без нейрослопа, исследования, разбор встреч, продуктовые спецификации. Содержимое проектов — ваше.

## Для человека

### Быстрый старт

1. Создайте пустую папку, лучше в папке с облачной синхронизацией.
2. Откройте её в Codex или Claude Code.
3. Отправьте в чат: «Вот шаблон проекта. Возьми его за основу и создай похожую структуру в нашей папке. https://github.com/miheydev/CheevOS_template». Если агент попросит разрешение записать скрытую папку `.agents` — подтвердите: в ней лежат скиллы.
4. Откройте **новый чат в этой же папке** и напишите `$setup` (в Claude Code — `/setup`). Агент задаст несколько вопросов о вас и ваших проектах, заполнит правила и заведёт папки проектов.

**Если агент не открыл ссылку или сообщил, что скиллы не установлены:** [скачайте ZIP шаблона](https://github.com/miheydev/CheevOS_template/archive/refs/heads/main.zip), распакуйте и откройте в Codex или Claude Code **саму распакованную папку**. Затем новый чат и `$setup`.

**Через git:** `git clone https://github.com/miheydev/CheevOS_template.git my-workspace` и откройте папку.

### Что внутри

```text
AGENTS.md                 правила для агента (Codex читает его, Claude Code — через CLAUDE.md)
CLAUDE.md                 одна строка: @AGENTS.md
PROJECTS.md               навигатор по проектам
SERVICES.md               сервисы и как их запускать (шаблон)
INBOX/                    входящие файлы на разбор
example-agency/           пример клиентского проекта
  AGENTS.md · CLAUDE.md · README.md
  CRM/{Active,Archive,Prospects}/
  Client-Meetings/
  Docs/{Strategy,Tasks,Content,Research}/
  INBOX/
knowledge-base/           личная база знаний (заготовка, наполняйте своим)
  AGENTS.md · CLAUDE.md · README.md
  Wiki/{index,current-focus,sources,log}.md + raw/
  Brand/Content/{tov-profiles,style-guides,Drafts}/
  Goals/ Ideas/ Learning/ Projects/ Finance/ Health/
skills/README.md          список скиллов с описаниями
.agents/skills/           скиллы: <имя>/SKILL.md
.claude/skills            ссылка на .agents/skills — для Claude Code
scripts/                  утилиты пространства
```

На Mac папки с точкой в начале имени скрыты в Finder — Cmd+Shift+. показывает их.

### Скиллы

Вызов: `$имя` в Codex, `/имя` в Claude Code. Или словами: «изучи эту статью», «разбери входящие». Полный список — [skills/README.md](skills/README.md).

| Задача | Скиллы |
|---|---|
| Начать и навести порядок | `setup`, `new-project`, `inbox`, `project-context-setup` |
| Знания | `llm-wiki`, `learn`, `video-review`, `youtube-transcript` |
| Тексты и голос | `ai-markers`, `tov-write`, `voice`, `write-post`, `mega-polish`, `content-ideas`, `content-pipeline` |
| Решения и анализ | `svetofor`, `zamesin`, `business-advisory-team`, `product-dev-team`, `idea-quickcheck`, `evaluate`, `automation-audit` |
| Исследования | `deep-research`, `prospect-research`, `prospect-brief`, `competitor-course`, `seo-research`, `scrape-catalog`, `apify-scraper` |
| Встречи и звонки | `meeting-transcript`, `call-analysis`, `call-quality-review` |
| Продукт и код | `feature-discovery`, `create-prd`, `prd-to-beads`, `senior-developer`, `security-review`, `agents-best-practices` |
| Документы и картинки | `create-docx`, `gen-image`, `design-system-extractor` |
| Служебные | `reflect`, `checkpoint`, `context-management`, `memory-audit`, `sync-all`, `skill-creator` |

Свой скилл: попросите агента «сделай скилл для …» — скилл `skill-creator` проведёт по шагам.

### Безопасность

- `.gitignore` исключает `.env`, ключи, токены, `.mcp.json`, логи и содержимое входящих.
- `AGENTS.md` запрещает хранить секреты вне `.env`, требует закреплять версии MCP-серверов и не отправлять персональные данные в интернет.
- Ключи для внешних сервисов (OpenAI, Apify и т. п.) — только в `.env`.

### Об авторе

Шаблон собрал Игорь Михеев — основатель AI Automation Agency (AAA), сооснователь клуба AI Practiq, автор курса AI Sprint, ведущий корпоративных программ обучения и AI Traction.

Шаблон вырос из рабочего пространства, через которое Игорь с помощью Claude Code и агентов управляет агентством: сделки, счета и документы, разбор встреч, контент, тендеры.

- Telegram-канал про ИИ и бизнес — [@i_mikheev](https://t.me/i_mikheev)
- LinkedIn — [igor-mikheev](https://www.linkedin.com/in/igor-mikheev/)
- Клуб AI Practiq — [@aipractiq](https://t.me/aipractiq)
- Блог на Sostav — [sostav.ru/blogs/293812](https://www.sostav.ru/blogs/293812)
- Программа «Claude Code для команд» — [ai-sprint.ru](https://ai-sprint.ru)

### Авторы и лицензии

- Шаблон — MIT.
- `skill-creator` — Anthropic, Apache-2.0 (`LICENSE.txt` в папке скилла), без изменений из [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator) на коммите `c82f95b`.
- `agents-best-practices` — Denis Shiryaev, MIT.
- `design-system-extractor` — MIT.
- `ai-markers` — на основе avoid-ai-writing, Conor Bronsdon, MIT.
- `apify-scraper` — форк Apify agent-skills, Apache-2.0 (`UPSTREAM.md`).
- Методы: LLM Wiki — Андрей Карпатый; AJTBD — Иван Замесин.

Прошлая версия шаблона, только для Claude Code, — тег `claude-code-v1`.

## Для ИИ-агента: как развернуть этот шаблон в папке пользователя

1. Если пользователь дал локальную копию, используй её только для чтения. Если дал ссылку — создай свою временную папку вне рабочей папки пользователя, скачай туда [архив](https://github.com/miheydev/CheevOS_template/archive/refs/heads/main.zip) и распакуй. Если установлен git, можно `git clone --depth 1` в ту же временную папку.
2. Проверь пути назначения. Если файл уже есть или путь ведёт через символическую ссылку — остановись и спроси. Файлы пользователя не перезаписывай.
3. Скопируй в **корень текущей папки пользователя** все файлы и папки шаблона, кроме `.git`, корневого `README.md` и `.agents`. Сохрани имена и содержимое, включая `.gitignore`, `CLAUDE.md` и вложенные README. Подпапку `CheevOS_template` не создавай. Символическую ссылку `.claude/skills` → `../.agents/skills` создай, если это возможно. В Windows, если ссылка не создаётся, создай соединение папок: `cmd /c mklink /J .claude\skills .agents\skills` (права администратора не нужны). Если не получилось ни то, ни другое, не копируй скиллы вместо ссылки, а скажи пользователю: «Codex скиллы увидит, а Claude Code — нет, пока в папке не появится `.claude/skills`».
4. Скажи: «Сейчас я попрошу разрешение записать скрытую папку `.agents` — в ней лежат скиллы, без неё не заработает `$setup`. Если появится запрос, подтвердите его». Затем **отдельным действием** скопируй папку `.agents` целиком. Если запись требует разрешения — используй штатный запрос приложения для этого копирования.
   - Если пользователь отказал или запрос недоступен, скажи: «Не получилось записать скрытую папку со скиллами. [Скачайте архив шаблона](https://github.com/miheydev/CheevOS_template/archive/refs/heads/main.zip), распакуйте его и откройте в Codex саму распакованную папку — в ней всё уже на месте. Потом откройте новый чат и напишите `$setup`». Не предлагай копировать скрытые файлы вручную, не создавай замену в `skills/` и не сообщай об успешной установке.
5. Проверь: в папке пользователя есть `AGENTS.md`, `PROJECTS.md`, `INBOX/`, `example-agency/`, `knowledge-base/`, `skills/README.md` и `.agents/skills/setup/SKILL.md`. Число папок в `.agents/skills/` совпадает с шаблоном.
6. Удали только ту временную папку, которую сам создал на шаге 1.
7. Скажи: «Структура готова. Откройте новый чат в этой папке и напишите `$setup` — я задам несколько вопросов о вас и ваших проектах и настрою пространство».
