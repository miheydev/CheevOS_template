# Методология извлечения дизайн-токенов

## Две стратегии

### A. Playwright (основная, работает на любых сайтах)

Скрипт `scripts/extract-tokens.js` выполняется в браузере и возвращает JSON.
Он автоматически собирает:
- CSS custom properties из `:root`
- Computed colors (text + background) с конвертацией в HEX
- Typography (families, scale по частоте, weights)
- Spacing (все padding/margin/gap)
- Effects (shadows, border-radius, transitions)
- Layout (max-widths, breakpoints из media queries)
- Components (buttons, cards, inputs — уникальные по стилю)

**После получения JSON** — твоя задача:
1. Классифицировать цвета (primary/secondary/neutral/semantic)
2. Определить типографическую иерархию
3. Найти base spacing unit
4. Сформировать финальные токены

### B. WebFetch (для статических сайтов с CSS-файлами)

Когда используешь WebFetch и парсишь CSS вручную, применяй эти паттерны.

## Regex-паттерны для парсинга CSS

### CSS Custom Properties
```
--[\w-]+:\s*[^;]+
```
Извлекает все CSS-переменные с их значениями.

### HEX-цвета
```
#(?:[0-9a-fA-F]{3,4}){1,2}\b
```

### RGB/RGBA
```
rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\s*,\s*[\d.]+)?\s*\)
```

### HSL/HSLA
```
hsla?\(\s*\d+\s*,\s*[\d.]+%\s*,\s*[\d.]+%(?:\s*,\s*[\d.]+)?\s*\)
```

### Font-family
```
font-family:\s*([^;]+)
```
Первое значение в стеке (до запятой) — целевой шрифт.

### Google Fonts import
```
fonts\.googleapis\.com/css2?\?family=([^&"'\s)]+)
```
Декодируй `+` → пробел, `|` → несколько шрифтов.

### Font-size
```
font-size:\s*([\d.]+(?:px|rem|em|%|vw))
```

### Box-shadow
```
box-shadow:\s*([^;]+)
```

### Border-radius
```
border-radius:\s*([\d.]+(?:px|rem|em|%)\s*(?:[\d.]+(?:px|rem|em|%)\s*){0,3})
```

### Media query breakpoints
```
@media[^{]*\(min-width:\s*([\d.]+(?:px|em|rem))\)
```

### Transition
```
transition:\s*([^;]+)
```

## Классификация цветов

После сбора всех уникальных цветов — классифицируй по контексту:

| Контекст использования | Роль токена |
|---|---|
| Фон CTA-кнопки, header, активные ссылки | `primary` |
| Второстепенные кнопки, hover-акценты | `secondary` |
| Яркие акценты (badges, highlights) | `accent` |
| Фон страницы | `bg-base` |
| Фон карточек, sections | `bg-surface` / `bg-muted` |
| Основной текст | `text-primary` |
| Вторичный текст (подписи, мета) | `text-secondary` |
| Границы, разделители | `border` |
| Зелёный в alerts/statuses | `success` |
| Красный в alerts/statuses | `error` |
| Жёлтый/оранжевый | `warning` |
| Голубой/синий info | `info` |

### Группировка оттенков

Если несколько цветов — вариации одного (например `#2563eb` и `#3b82f6`):
- Более тёмный → `-600`, более светлый → `-500`
- НЕ достраивай полную шкалу 50-950, записывай только найденные

## Определение base spacing unit

1. Собери все уникальные значения spacing из JSON
2. Конвертируй в px (если rem → × 16)
3. Отсортируй по возрастанию
4. Найди НОД:
   - Все кратны 8 → `base = 8px`
   - Все кратны 4 → `base = 4px`
   - Смешанные → `base = 4px`
5. Построй шкалу из фактических значений:
   ```
   --spacing-1: 4px;   /* 0.5 base */
   --spacing-2: 8px;   /* 1 base */
   --spacing-3: 12px;  /* 1.5 base */
   --spacing-4: 16px;  /* 2 base */
   ```

## Типографическая иерархия

Из font scale (отсортирован по частоте):
1. Самый частый размер → `text-base` (body)
2. Размеры меньше body → `text-sm`, `text-xs`
3. Размеры больше body → `text-lg`, `text-xl`, `text-2xl`, ...
4. Самый большой → обычно h1

Маппинг:
```
text-xs:  10-12px  (captions, fine print)
text-sm:  13-14px  (secondary text, labels)
text-base: 15-18px (body text — THE most frequent)
text-lg:  18-20px  (lead paragraphs, subheadings)
text-xl:  20-24px  (h4-h3)
text-2xl: 24-30px  (h3-h2)
text-3xl: 30-36px  (h2)
text-4xl: 36-48px  (h1)
text-5xl: 48-64px  (hero headings)
```

## Работа с фреймворками

### Tailwind-сайты
Если в HTML видны utility-классы:
- `bg-blue-500` → `#3b82f6` (стандартная палитра Tailwind)
- `text-gray-700` → `#374151`
- Кастомные классы (`bg-brand`) → значения только через computed styles (Playwright)
- Tailwind v4: CSS variables `--color-*`, `--spacing-*`

### Bootstrap
Ключевые переменные: `--bs-primary`, `--bs-secondary`, `--bs-body-bg`, `--bs-body-color`, `--bs-font-sans-serif`

### CSS-in-JS (styled-components, Emotion, MUI)
- Стили в `<style>` тегах — парси как обычный CSS
- Хешированные классы (`.css-1a2b3c`) — бесполезны для именования, но значения валидны
- Лучше полагаться на Playwright `getComputedStyle`

## Степени уверенности

Каждый токен помечай:
- `extracted` — точное значение из CSS custom property
- `computed` — из `getComputedStyle()`, конвертация rgb→hex
- `inferred` — предположение (например, "этот синий вероятно primary, т.к. используется в CTA")

В финальных артефактах:
```css
--color-primary: #2563eb; /* extracted: --primary in :root */
--color-surface: #f8fafc; /* computed: background of .card elements */
--color-accent: #f59e0b;  /* inferred: used in badges, likely accent */
```

## Dark mode

Если `scripts/extract-tokens.js` запускался дважды (light + dark):
1. Сравни JSON-ы — найди изменившиеся значения
2. Только изменившиеся цвета идут в dark-тему
3. Если значения идентичны — dark mode не поддерживается сайтом
4. В CSS: используй `@media (prefers-color-scheme: dark)` или `[data-theme="dark"]`
