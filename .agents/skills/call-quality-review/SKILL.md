---
name: call-quality-review
description: "Самоанализ качества проведения встречи: оценка по критериям, сильные стороны, зоны роста, упущенные возможности, баланс разговора и топ-3 действия для улучшения навыков продаж и переговоров. Анализирует, КАК команда вела встречу, а не содержание сделки. Вызывай, когда пользователь даёт транскрипт встречи и хочет оценить свою работу. Триггеры: «оцени качество встречи», «разбери, как я провёл встречу», «самоанализ переговоров», «как я продавал»."
---

# Meeting Quality Analysis

Analyze a client meeting transcript with focus on **the quality of how the meeting was conducted** by our team (not the content/deal). Write the result in Russian (the headings below are the template to output).

Goal: Identify patterns, help improve sales and negotiation skills.

Input: the transcript from the user's request (pasted text or a file they point to). For the content/deal analysis of the same call use skill `call-analysis` instead.

---

## 1. ОБЩАЯ ИНФОРМАЦИЯ

- Date and duration of the meeting
- Participants (our side / client)
- Meeting type (discovery / presentation / negotiation / status)
- Meeting goal (what we wanted to achieve)

---

## 2. ОЦЕНКА КАЧЕСТВА

**Общая оценка: X/10**

### Scoring criteria:

| Критерий | Оценка | Комментарий |
|-----------|-------|---------|
| Структура встречи | /10 | Was there a clear agenda, timing |
| Активное слушание | /10 | Speaking ratio (should be 30/70) |
| Качество вопросов | /10 | Open-ended, deepening, clarifying |
| Выявление потребностей | /10 | Did we understand pains, budget, decision makers, timelines |
| Презентация ценности | /10 | Focus on client benefits, examples |
| Работа с возражениями | /10 | How we responded to doubts |
| Фиксация договорённостей | /10 | Clear next steps with dates |

---

## 3. СИЛЬНЫЕ СТОРОНЫ

What was done well (with quotes from the transcript, verbatim):

```
### [Аспект 1]
- **Что:** [Описание]
- **Цитата:** «[Конкретная цитата со встречи]»
- **Почему это работает:** [Объяснение]
```

---

## 4. ЗОНЫ РОСТА

What can be improved (with quotes and recommendations):

```
### [Проблема 1]
- **Что произошло:** [Описание момента]
- **Цитата:** «[Что было сказано или НЕ сказано]»
- **Почему это неэффективно:** [Объяснение]
- **Как лучше:** [Конкретная альтернатива]
```

---

## 5. УПУЩЕННЫЕ ВОЗМОЖНОСТИ

Moments where we could have gone deeper but didn't:

- **Момент:** [Описание]
  - **Что можно было спросить/сделать:** [Вопрос или действие]
  - **Почему это важно:** [Ценность]

---

## 6. БАЛАНС РАЗГОВОРА

### Доля речи:
- Наша сторона: X%
- Клиент: Y%
- **Оценка:** [Хорошо / Нужно больше слушать / Нужно больше говорить]

### Типы реплик с нашей стороны:
| Тип | Кол-во | Комментарий |
|------|-------|---------|
| Открытые вопросы | | |
| Закрытые вопросы | | |
| Утверждения / презентация | | |
| Активное слушание («ага», «понял») | | |
| Резюмирование | | |

Count and ratios must come from the transcript. If the transcript has no speaker labels or timestamps, say so and mark the ratio as «не определено» instead of estimating.

---

## 7. РЕКОМЕНДАЦИИ НА БУДУЩЕЕ

### До встречи:
- [Совет 1]
- [Совет 2]

### Во время встречи:
- [Совет 1]
- [Совет 2]

### После встречи:
- [Совет 1]
- [Совет 2]

---

## 8. ТОП-3 ДЕЙСТВИЯ ДЛЯ УЛУЧШЕНИЯ

Based on the analysis, three key actions for the next meeting:

1. **[Действие 1]** — [Почему это важно]
2. **[Действие 2]** — [Почему это важно]
3. **[Действие 3]** — [Почему это важно]

---

## 9. ЗАПИСЬ В ДАШБОРД

Brief record to add to `example-agency/Client-Meetings/Dashboard.md` (if the file does not exist, create it in the same folder or in the `Client-Meetings/` folder of the user's project):

```markdown
### YYYY-MM-DD | Клиент | Оценка: X/10

**Контакт:** [Имя] ([Роль])
**Длительность:** ~XX минут
**Тип:** [Тип встречи]

#### Сильные стороны:
- [Пункт 1]
- [Пункт 2]

#### Зоны роста:
- [Пункт 1]
- [Пункт 2]
```
