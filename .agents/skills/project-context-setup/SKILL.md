---
name: project-context-setup
description: "Create the 4 foundational context files for a new project: project description, audience, competitors, tone of voice. Use when starting a new project or product so any AI tool working in it gives more accurate answers. Триггеры: «настрой контекст проекта», «создай базовые файлы проекта», «опиши новый проект», «аудитория, конкуренты и tone of voice для проекта», «project-context-setup»."
---

# Project Context Setup

You are helping create a foundational context for a new project. Every project should have 4 fundamental files that radically improve the quality of AI work within that project. Even if nothing else is done, simply working within this context produces significantly better results.

---

## PROCESS

### Step 1: Gather information

Read the user's request (the topic, link or text they wrote together with the skill call). It may contain:
- Project name
- Brief description
- Or just a topic/idea

Ask the user questions for each of the 4 files (all in one block, not one at a time). Ask them in Russian, unless the user writes in another language:

**About the project:**
- What is this product/service? In one sentence.
- What problem does it solve?
- Current stage (idea / MVP / working product)?
- Key metrics or goals?

**About the audience:**
- Who is the primary user? (role, company size, context)
- Why do they need this? What is their pain?
- How do they solve this problem now (without your product)?
- What would make them say "wow"?

**About competitors:**
- Who are the main 3-5 competitors (or alternatives)?
- How does your approach differ?
- Why would a client choose you over them?

**About tone of voice:**
- Formal or informal?
- Key words/terms you use?
- What do you definitely NOT say? (anti-patterns)
- Examples of communication you like (brands, authors)?

### Step 2: Determine the location

Choose a folder for the project:
- If it is a client project of the agency → `example-agency/CRM/Active/[client]/` (or the matching client folder in the user's own workspace)
- If it is a personal project → `example-knowledge-base/Projects/Active/[project]/`
- If it is a new standalone project → create a folder for it at the workspace root, and add it to `PROJECTS.md`
- If none of these fits → the `Docs/` folder of the current project

If the location is unclear, name your choice in one line and ask the user to confirm before creating files.

### Step 3: Create 4 files

Create files in the project folder:

---

#### File 1: `project-description.md`

```markdown
# [Название проекта]

## Что это
[1-2 предложения — суть продукта]

## Проблема
[Какую проблему решает, для кого]

## Решение
[Как решает, ключевой механизм]

## Стадия
[Идея / MVP / Работающий продукт / Масштабирование]

## Ключевые метрики
- [метрика 1]: [текущее значение → целевое]
- [метрика 2]: [текущее значение → целевое]

## Tech Stack (если применимо)
- [технология]: [зачем]

## Ключевые ограничения
- [ограничение 1]
- [ограничение 2]
```

---

#### File 2: `audience.md`

```markdown
# Аудитория: [Название проекта]

## Основной сегмент

**Кто:** [роль, размер компании, контекст]
**Боль:** [главная проблема, которую решаем]
**Текущее решение:** [как живут без нас]
**Момент осознания:** [когда понимают, что нужен наш продукт]
**"Вау" момент:** [что заставляет сказать "беру!"]

## Jobs to Be Done
1. Когда я [ситуация], я хочу [действие], чтобы [результат]
2. ...

## Что важно для них
- [приоритет 1]
- [приоритет 2]

## Что их отталкивает
- [антипаттерн 1]
- [антипаттерн 2]

## Цитаты / голос клиента
> "[реальная или типичная цитата]"
```

---

#### File 3: `competitors.md`

```markdown
# Конкуренты: [Название проекта]

## Ландшафт

| Конкурент | Тип | Сильные стороны | Слабые стороны | Цена |
|-----------|-----|----------------|----------------|------|
| [имя] | [прямой/косвенный/альтернатива] | ... | ... | ... |

## Наше отличие

**Positioning statement:**
Для [аудитория], которые [проблема], [продукт] — это [категория], которая [ключевое отличие]. В отличие от [главный конкурент], мы [главное преимущество].

## Чему стоит научиться у конкурентов
- У [конкурент 1]: [что делают хорошо]
- У [конкурент 2]: [что делают хорошо]

## Чего НЕ делать как конкуренты
- [антипаттерн от конкурента]
```

---

#### File 4: `tone-of-voice.md`

```markdown
# Tone of Voice: [Название проекта]

## Характер бренда
[3-5 прилагательных, описывающих тон]

## Мы звучим как
- [описание стиля]
- [пример фразы в нашем стиле]

## Мы НЕ звучим как
- [антипаттерн]
- [пример фразы НЕ в нашем стиле]

## Ключевые термины
| Мы говорим | Мы НЕ говорим |
|-----------|---------------|
| [термин] | [антитермин] |

## Примеры (reference)
- [бренд/автор, стиль которого близок]

## Правила
1. [правило коммуникации 1]
2. [правило коммуникации 2]
```

---

### Step 4: Confirm

Show the user a brief summary of all 4 files (in Russian). Ask if any adjustments are needed.

---

## IMPORTANT RULES

1. **Ask questions in one block**, not one at a time — so the user can answer in a single go.
2. **If the user doesn't know the answer** — suggest options based on the project description.
3. **Don't overload the files.** Short and precise beats long and vague.
4. **Use the user's language.** If they say "юзеры" — don't write "пользователи".
5. **Files must be useful for AI.** The goal is for any AI tool reading these files to give significantly more accurate answers about the project.
