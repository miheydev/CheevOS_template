---
name: call-analysis
description: "Анализирует транскрипт клиентского созвона для сервисной компании: краткий конспект или глубокий разбор (контекст клиента, скрытые сигналы, возможности, action items, оценка сделки). Вызывай, когда пользователь даёт транскрипт или запись разговора с клиентом. Триггеры: «разбери созвон», «проанализируй звонок», «конспект встречи», «кратко по звонку», «что решили на встрече»."
---

# Client Call Analysis

Analyze a client call transcript for a service company. Write the result in Russian (the headings below are the template to output).

> **Нет читаемого транскрипта?** Сначала получи транскрипт с разметкой по спикерам, тайм-кодами и честной шапкой про качество распознавания (если в среде есть скилл `meeting-transcript` — используй его). Анализировать сплошной поток без реплик — значит перемешать, кто что сказал.

Input: the transcript from the user's request (pasted text or a file they point to).

## Mode selection

Determine the mode based on the user's request:
- **«summary»** / «brief» / «кратко» / «конспект» → **Light mode** (sections 0 and 5 only)
- Otherwise → **Full analysis** (all sections)

## 0. СВОДКА (always)

### Участники
- Who was in the conversation (both sides)

### Основные темы
- Key topics discussed

### Ключевые решения
- What was decided

### Договорённости и action items
- Who needs to do what, deadlines (if stated)

### Открытые вопросы
- What remains unresolved

### Важные цитаты
- Verbatim quotes worth preserving

### Краткий итог
2–3 sentences on the main substance of the conversation

**If mode is «summary» — stop here.** Otherwise continue with full analysis ↓

## 1. ОБЩАЯ ИНФОРМАЦИЯ
- Client / Company
- Client-side participants
- Our-side participants
- Date and duration
- Meeting type (discovery / status / presentation / problem)

## 2. КОНТЕКСТ КЛИЕНТА
- Industry and company size
- Current pains and needs
- Budget constraints (if stated)
- Timeline and urgency
- Decision makers

## 3. АНАЛИЗ КОММУНИКАЦИИ

**Что клиент сказал прямо:**
- Explicit requests and requirements
- Stated problems
- Direct questions

**Что клиент имел в виду (между строк):**
- Hidden concerns
- Unstated expectations
- Political factors

**Эмоциональный тон:**
- Level of interest
- Points of tension
- Positive moments

## 4. ВОЗМОЖНОСТИ
- Primary request (scope)
- Additional opportunities (upsell)
- Potential project risks

## 5. ACTION ITEMS
| Что | Кто | Срок |
|------|-----|---------|

## 6. РЕКОМЕНДАЦИИ
- Next steps
- What to prepare for the next meeting
- What to pay attention to

## 7. ОЦЕНКА СДЕЛКИ
- Вероятность закрытия: ___%
- Потенциальный бюджет: ___
- Приоритет: высокий / средний / низкий

Only state numbers (probability, budget) that you can support from the transcript; otherwise write «не определено по транскрипту» and say why.
