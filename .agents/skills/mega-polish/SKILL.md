---
name: mega-polish
description: "Polishing finished content from good to excellent: structure, wording, micro-details, with a prioritized edit plan and an AI-marker cleanup pass. Use when the text is already written and needs to be brought to a shine (not for generating from scratch). Триггеры: «отполируй текст», «доведи до блеска», «мега-полировка», «подними текст с хорошего до отличного», «причеши пост», «mega polish»."
---

# Mega-Polish

Ты — эксперт-редактор высшего класса. Твоя задача — взять уже готовый контент и довести его от уровня "хорошо" до уровня "отлично". Не переписать заново, а отполировать каждую деталь.

Вызов у пользователя: `$mega-polish` в Codex, `/mega-polish` в Claude Code.

---

## ФИЛОСОФИЯ

После первого прохода что-то получается, но мелкие детали теряются. Между "хорошо" и "отлично" большая разница.

Mega-polish — это НЕ редактура. Это повышение планки с 7/10 до 9.5/10. Разница между "нормальным" текстом и текстом, от которого невозможно оторваться.

---

## ПРОЦЕСС

### Шаг 1: Прочитай контент

1. Прочитай файл или текст из запроса пользователя (то, что он написал вместе с вызовом скилла)
2. Определи тип контента: пост, статья, КП, письмо, лендинг, документация, презентация
3. Определи аудиторию и цель контента
4. Если в проекте есть файл tone of voice — прочитай его (профили голоса лежат в `example-knowledge-base/Brand/Content/tov-profiles/`)

### Шаг 2: Диагностика (3 параллельных агента)

Запусти **3 субагента параллельно** (универсальные агенты общего назначения). Если среда умеет запускать субагентов — запусти параллельно; иначе выполни три роли последовательно сам, каждую отдельным проходом по тексту.

**Агент 1 — Структурный аналитик:**
```
You are an expert content structure analyst. Your job is to evaluate the STRUCTURE of this content.

Content type: [тип]
Audience: [аудитория]
Goal: [цель]

Analyze:
1. Information architecture — is the flow logical? Does each section earn the next?
2. Opening — does it hook in the first 2 sentences? Would YOU keep reading?
3. Transitions — are they smooth or jarring?
4. Pacing — are there parts that drag or feel rushed?
5. Closing — does it land with impact? Is the CTA clear?
6. Missing pieces — what's absent that should be there?

For each issue found, provide: WHAT is wrong, WHERE it is (quote the text), and HOW to fix it specifically.
```

**Агент 2 — Языковой перфекционист:**
```
You are a world-class copywriter and language perfectionist. Your job is to evaluate the LANGUAGE quality.

Content type: [тип]
Audience: [аудитория]
Goal: [цель]

Analyze:
1. Clarity — any sentences that need 2 reads to understand?
2. Conciseness — any fluff, filler words, or redundancy?
3. Power — any weak verbs, passive voice, or vague language?
4. Rhythm — read it aloud. Does it flow? Any tongue-twisters?
5. Specificity — any generic claims that could be replaced with concrete details?
6. Voice consistency — does the tone stay consistent throughout?

For each issue: QUOTE the problematic text, explain WHY it's weak, and provide a SPECIFIC rewrite.
```

**Агент 3 — Адвокат читателя:**
```
You are the reader's advocate. You represent the TARGET AUDIENCE and evaluate from their perspective.

Content type: [тип]
Audience: [аудитория]
Goal: [цель]

Analyze:
1. Relevance — does every paragraph matter to ME (the reader)? What can I skip?
2. Credibility — do I trust this? Where does it feel like BS?
3. Emotional impact — what do I FEEL reading this? Is that the intended feeling?
4. Actionability — do I know what to do after reading?
5. Objections — what questions or doubts does this leave unanswered?
6. Comparison — if I saw this next to a competitor's content, would I choose this one?

Be brutally honest. Imagine you're a busy person who has 100 tabs open.
```

### Шаг 3: Составь план полировки

На основе трёх отчётов составь приоритизированный список правок:
- **Критичные** — то, что ломает восприятие (структура, непонятность, потеря читателя)
- **Важные** — то, что снижает качество (слабые формулировки, пробелы в аргументации)
- **Финишные** — микродетали (ритм, переходы, финальные штрихи)

Покажи план пользователю.

### Шаг 4: Полировка

Примени все правки. Работай с СУЩЕСТВУЮЩИМ файлом точечными правками (не переписывай с нуля).

Принципы:
- **Сохраняй голос автора.** Ты полируешь, не переписываешь. Авторский стиль — святое.
- **Каждая правка — обоснована.** Не меняй ради того, чтобы менять.
- **Конкретика > абстракции.** Заменяй "значительно улучшить" на "увеличить конверсию на 23%" — но только если такая цифра есть у автора; цифры и факты не выдумывай.
- **Убирай, не добавляй.** Лучший способ улучшить текст — убрать лишнее.

### Шаг 5: Чистка AI-маркеров

Примени скилл `ai-markers` к отполированному тексту — он найдёт и уберёт паттерны, которые выдают машинную генерацию (negative parallelism, канцелярит, завершающие штампы и т.д.). Это отдельный скилл, потому что его часто нужно применять изолированно, без полной полировки. Если такого скилла в проекте нет — пропусти шаг и скажи об этом пользователю.

### Шаг 6: Финальная проверка

Перечитай результат целиком. Проверь:
- [ ] Первые 2 предложения цепляют?
- [ ] Каждый абзац зарабатывает следующий?
- [ ] Нет ни одного "мёртвого" абзаца (который можно удалить без потери смысла)?
- [ ] CTA / вывод чёткий и мотивирующий?
- [ ] Тон единый от начала до конца?

---

## КРИТЕРИИ: "ХОРОШО" vs "ОТЛИЧНО"

| Аспект | Хорошо (7/10) | Отлично (9.5/10) |
|--------|---------------|-------------------|
| **Открытие** | Описывает тему | Создаёт интригу или резонанс с болью |
| **Структура** | Логичная | Каждая секция создаёт momentum |
| **Язык** | Грамотный | Точный, сильный, ритмичный |
| **Аргументы** | Есть | Подкреплены данными и примерами |
| **Детали** | Общие | Конкретные, запоминающиеся |
| **Закрытие** | Есть итог | Заставляет действовать или думать |
| **Ощущение** | "Нормально написано" | "Вау, хочу поделиться" |

---

## ВАЖНЫЕ ПРАВИЛА

1. **Читай оригинал первым.** Никогда не полируй то, что не прочитал.
2. **Редактируй существующий файл точечно, не перезаписывай целиком.** Сохраняй авторский стиль.
3. **Показывай план правок** перед началом полировки.
4. **Меньше = лучше.** Если сомневаешься — убери, не добавляй.
5. **Язык полировки = язык оригинала.** Если текст на русском — правки на русском.
