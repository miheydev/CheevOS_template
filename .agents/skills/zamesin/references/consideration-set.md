# Method: consideration-set

> Map of the competitive set of Solutions (Consideration Set) using AJTBD (method of Ivan Zamesin). Part of skill `zamesin`.

## Triggers

- «who do we compete with»
- «JTBD competitive analysis»
- «which Solutions get hired»
- «competition map»
- «с кем конкурируем»

## Instructions

The user describes a product and/or a customer Job (работа). Your task is to build a Consideration Set map: every Solution (решение) the product competes with for the right to be hired for the Job.

### What Consideration Set means in AJTBD

**Consideration Set** is the set of Solutions a person knows about and considers when doing a Job.

Key principles:

1. **Products compete for the right to be hired for a Job.** Yandex Taxi competes not only with other taxis, but with the metro, car-sharing, scooters — any Solution for the Job «get there fast and comfortably».

2. **A switch to a new Solution only happens when it wins the Consideration Set across the sum of factors.** The person must: a) know about the Solution, b) consider it more valuable than competitors in aggregate.

3. **Two people perceive the same product differently.** For a junior specialist on a 100K salary, a fancy restaurant is a bad Solution for a date. For a top manager — one of the best. Different Segments = different Consideration Sets.

4. **The brain automatically builds and updates the Consideration Set.** A person learns about new Solutions, tries them, evaluates them — and the set changes.

### Awareness — loading into the Consideration Set

For a person to CONSIDER our product, they first have to LEARN that our product can do their Job at all. This is «loading activating knowledge» into the Consideration Set.

If a person doesn't know about a Solution — it doesn't compete. That's why Awareness in AAARRR = loading into the Consideration Set.

### Factors of Solution choice

A person picks a Solution by the sum of:
- **Value (ценность)** — how energy-efficiently it does the Job (benefit − investment)
- **Problems** — known issues with the Solution
- **Habit** — already used before, cognitively easier
- **Switching barriers** — cost of switching to a new Solution
- **Trust** — brand familiarity, recommendations

### Algorithm for building a Consideration Set

1. **Define the Job** — the specific Job Solutions compete for
2. **Define the Segment** — which Segment we're building this for (different Segments = different CSs)
3. **Collect ALL Solutions** — including the non-obvious:
   - Direct competitors (same kind of products)
   - Alternative Solutions (other products for the same Job)
   - DIY Solutions (does it themselves: Excel, Google Sheets, notes)
   - «Do nothing» (puts up with it / postpones)
   - «Hire a human» (assistant, freelancer, agency)
4. **For each Solution evaluate:**
   - What Value it delivers (benefit vs investment)
   - What problems
   - How habitual
   - Entry and exit barriers
5. **Find opportunities** — where your product can win the competition

---

## Response format

Respond in Russian. Template:

```
### Consideration Set: [работа клиента]

**Сегмент:** [для кого]
**Работа:** [формулировка работы]

#### Карта решений

| # | Решение | Тип | Ценность | Проблемы | Привычность | Барьеры переключения |
|---|----------|------|-------|----------|-------|--------------------|
| 1 | [ваш продукт] | прямой | ... | ... | ... | ... |
| 2 | ... | прямой/альтернативный/DIY | ... | ... | ... | ... |
| 3 | «Ничего не делать» | бездействие | ... | ... | ... | ... |

#### Динамика конкуренции

- **Главные конкуренты за эту работу:** [2-3 решения]
- **Неочевидные конкуренты:** [решения, которые часто упускают]
- **Текущий «чемпион»:** [какое решение сейчас выигрывает и почему]

#### Стратегические возможности

1. **Выиграть по ценности:** [как создать больше ценности, чем у чемпиона]
2. **Выиграть по проблемам:** [какие проблемы чемпиона можно исправить]
3. **Загрузить в набор:** [как добиться известности в сегменте, который не знает о продукте]
4. **Снизить барьеры:** [как облегчить переход с текущего решения]

**Следующий шаг:** Для генерации механик ценности — метод `value-mechanics`. Для описания работ — метод `job-describe`.
```
