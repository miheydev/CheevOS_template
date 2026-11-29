---
name: design-system-extractor
description: >
  Extract a comprehensive design system from any live website. Use this skill when the user
  wants to reverse-engineer, replicate, or document the visual language of a website — colors,
  typography, spacing, shadows, borders, components, layout patterns. Triggers on: "дизайн-система",
  "design system", "извлечь стили", "extract styles", "скопировать дизайн", "replicate design",
  "проанализировать сайт", "analyze website design", "UI audit", "visual audit", "стиль сайта",
  "design tokens from site", "как выглядит сайт", "webarchive". Also triggers when user provides
  a URL and asks to build something "в стиле этого сайта" or "like that site", or provides a
  .webarchive or .pdf file of a website.
license: MIT
---

# Design System Extractor

Извлекает полную дизайн-систему из сайта и генерирует готовые артефакты.

**Ввод:** URL, `.webarchive`, `.pdf` сайта, или комбинация. Чем больше источников — тем точнее результат.

---

## Иерархия источников (от лучшего к худшему)

| Источник | Точность | Что даёт |
|---|---|---|
| **1. .webarchive** | Полный CSS, шрифты, HTML, изображения | Все стили, @font-face, полная палитра |
| **2. PDF сайта** | Визуальная верификация | Реальный вид, композиция, что не видно в CSS |
| **3. Playwright** | Computed styles, скриншоты | Рендеренные стили, dark mode |
| **4. WebFetch** | Только HTML + доступные CSS-файлы | Fallback, часто неполный |

**Лучший результат:** webarchive (стили) + PDF (визуальная проверка). Попроси пользователя предоставить оба, если возможно.

---

## Phase 0 — Определение источников

Проверь, что есть у пользователя:

1. **Webarchive** — ищи `.webarchive` файл в INBOX или папке сделки
2. **PDF** — ищи `.pdf` с названием сайта
3. **URL** — для Playwright/WebFetch

Если есть webarchive → **начни с него** (Phase 1A). Это самый полный источник.
Если есть только URL → Playwright (Phase 1B), fallback на WebFetch (Phase 1C).
PDF → всегда используй для визуальной верификации (Phase 2).

## Phase 1A — Извлечение из webarchive (приоритетный путь)

Запусти скрипт:
```bash
python3 ~/.Codex/skills/design-system-extractor/scripts/parse-webarchive.py "<path-to-file.webarchive>" --output-dir /tmp/ds-extract
```

Скрипт извлекает из бинарного plist:
- **Все CSS-файлы** — полный исходный CSS (не минифицированный WebFetch-вариант)
- **Шрифты** (.woff2, .woff, .ttf) — реальные шрифты сайта
- **HTML** — полный rendered HTML
- **Изображения** — логотипы, иконки, hero-изображения

Затем анализирует CSS:
- **@font-face** — семейства, начертания, файлы
- **Частотный анализ цветов** — все HEX/RGB из CSS, отсортированные по частоте использования
- **Top font-size** — все размеры с частотой
- **Border-radius** — все значения с частотой
- **font-family usage** — какие шрифты сколько раз используются

**Почему webarchive лучше остальных:**
- Содержит ВСЕ CSS-файлы сайта (не только те, что в `<link>`)
- Содержит шрифты — можно подключить в артефактах
- Содержит полный HTML — все компоненты, все inline-стили
- Не зависит от Cloudflare, CAPTCHA, JS-рендеринга
- Safari сохраняет полностью отрендеренную страницу

**Как пользователь может создать webarchive:**
Safari → File → Save As → формат "Web Archive (.webarchive)"

## Phase 1B — Извлечение через Playwright

```bash
python3 ~/.Codex/skills/design-system-extractor/scripts/extract.py "<URL>" --dark-mode --output-dir /tmp/ds-extract
```

Скрипт через Playwright:
- Открывает страницу (ждёт networkidle, fallback на domcontentloaded)
- Снимает full-page скриншоты (light + dark)
- Выполняет `extract-tokens.js` в контексте браузера

**Если Playwright не установлен:**
```bash
pip install playwright && playwright install chromium
```

**Если сайт не загружается** (таймаут, Cloudflare) → попроси webarchive или переходи к WebFetch.

## Phase 1C — Fallback: WebFetch

1. Fetch HTML через WebFetch (text mode)
2. Извлечь `<link rel="stylesheet">` URLs, fetch каждый
3. Парсить CSS вручную по regex из [extraction-guide.md](./reference/extraction-guide.md)

## Phase 2 — Визуальная верификация

**Обязательный шаг.** Используй любой доступный визуальный источник:

1. **PDF сайта** → рендери через PyMuPDF: `fitz.open(path)` → `page.get_pixmap(dpi=150)` → `.save(png)`
2. **Playwright-скриншот** → `/tmp/ds-extract/screenshot-light.png`
3. **Скриншот от пользователя** → Read tool

Посмотри на изображение и зафиксируй:
- **Общее впечатление** — минималистичный, корпоративный, игривый, luxury, brutalist
- **Реальные акцентные цвета** — что выделяется на странице (CSS-частота ≠ визуальная значимость!)
- **Тёмные/цветные секции** — какие секции имеют не-белый фон
- **Кнопки** — реальный цвет и форма CTA
- **Визуальная иерархия** — что привлекает внимание первым
- **Иконографический стиль** — outlined, filled, duotone

**КРИТИЧЕСКИ ВАЖНО:** Визуальная проверка корректирует CSS-анализ. Пример: цвет может встречаться 200 раз в CSS (из-за WordPress-дефолтов), но не быть реальным бренд-цветом. Только визуальная проверка отделяет настоящую палитру от шума.

## Phase 3 — Классификация и токенизация

Загрузи [extraction-guide.md](./reference/extraction-guide.md) для детальной методологии.

### Colors
1. **Частотный анализ из CSS** — top-30 цветов по количеству использований
2. **Визуальная проверка** — какие из них реально видны на сайте
3. **Классификация**: primary (CTA, заголовки), accent (выделение), dark (фон тёмных секций), bg (фон светлых секций), neutral (серые)
4. Фильтрация шума: WP-дефолты, admin-цвета, swiper/плагин-цвета — не включать

### Typography
- **@font-face** → реальные шрифты (не предполагай, если не найдены)
- **font-family frequency** → heading font (меньше вхождений, крупные размеры) vs body font (больше вхождений)
- **font-size frequency** → маппинг на scale (самый частый = sm/base, посмотри контекст)
- **Копируй шрифтовые файлы** (.woff2) из webarchive в output — для использования в артефактах

### Spacing
- Из CSS: все padding, margin, gap → определи base unit (НОД)
- Построй шкалу из фактических значений

### Effects & Layout
- **border-radius frequency** — самый частый = основной радиус карточек/блоков
- Shadows, breakpoints, max-width

## Phase 4 — Генерация артефактов

Создай папку и сгенерируй **все файлы без вопросов:**

### 1. `design-tokens.json` — W3C Design Tokens format
```json
{
  "color": {
    "primary": { "$value": "#0076ce", "$type": "color", "$description": "extracted: 123x in CSS" }
  },
  "font": {
    "family": {
      "heading": { "$value": "AnselmSans, sans-serif", "$type": "fontFamily" }
    }
  }
}
```

### 2. `design-system.css` — CSS Custom Properties

### 3. `tailwind.config.js` — Tailwind Config

### 4. `design-system.html` — живая Style Guide
Используй подход из `/frontend-design`:
- **Design Character** — визуальные наблюдения из Phase 2
- **Color Palette** — свотчи с HEX, сгруппированные по ролям
- **Typography** — реальные шрифты (подключены из скопированных .woff2), вся шкала
- **Spacing Scale** — визуальные блоки
- **Effects** — shadows, radii
- **Components** — кнопки, карточки, инпуты

### 5. Шрифтовые файлы (.woff2)
Копируй из webarchive — для использования в HTML style guide и презентациях.

## Phase 5 — Доставка

1. Запиши файлы
2. Покажи визуальный референс (PDF/скриншот) пользователю
3. Резюме в чат:
   - Источники (webarchive/PDF/Playwright/WebFetch)
   - N цветов / N шрифтов / N CSS vars / N компонентов
   - Характер дизайна
   - Список файлов с путями
4. **Перемести использованные файлы из INBOX** в папку сделки/проекта

## Принципы

- **Webarchive > Playwright > WebFetch.** Всегда используй лучший доступный источник.
- **Визуальная верификация обязательна.** CSS-частота ≠ визуальная значимость.
- **Точность > полнота.** 15 точных токенов лучше 50 с шумом.
- **Копируй шрифты.** Без реальных .woff2 артефакты неполны.
- **Помечай источник:** `extracted` (CSS), `computed` (getComputedStyle), `visual` (из скриншота).
- **Не фантазируй.** Нет в данных = не включай.
- **Минимум вопросов.** Но попроси webarchive/PDF если есть только URL — результат будет в разы лучше.
