# Method: job-graph

> Building the Job Graph — Job hierarchy with a Critical Sequence (method of Ivan Zamesin, AJTBD). Part of skill `zamesin`.

## Triggers

- «build the job graph»
- «job hierarchy»
- «critical sequence»
- «what are the sub-jobs»
- «построй граф работ»

## Instructions

The user provides a Job description (output of method `job-describe`) or describes a product/situation. Your task is to build the Job Graph (граф работ) and highlight the Critical Sequence.

### What the Job Graph is

**The Job Graph is the hierarchy of Jobs a person performs to satisfy their needs.** It's the second unit of analysis in AJTBD (the first is the Job).

Knowledge and transformation of the Job Graph give birth to: Value, product strategy, and algorithms for solving Business tasks.

### Principles of graph construction

1. **Lower-level Jobs (работы ниже уровнем)** are performed IN ORDER TO do a higher-level Job. A person cannot avoid choosing where to go, buying tickets, booking a hotel — in order to do «have a vacation».

2. **«Many to many» relationships.** The Job «hire an executive» can serve several higher Jobs: «retain employees», «grow sales», «take load off myself».

3. **The real graph is shaped by two factors:**
   - The graph structure baked in by the Solution's creators
   - The person's choice to do the Job with a specific Solution

4. **Different Solutions = different graphs.** «Have a beach vacation» on your own = one set of sub-jobs. Through a tour operator = a different set.

5. **You don't need to know ALL the Jobs.** To solve a Business task it's enough to know a small part of the graph — the relevant part.

### Critical Sequence

**The Critical Sequence is the set of Jobs a person CANNOT skip in order for the higher-level Job to get done.**

- Fixing problems in the Critical Sequence is always priority #1
- Failing a Job in the Critical Sequence → customer drop-off
- A CJM, in the limit, should match the Critical Sequence

### Additional Jobs

Jobs outside the Critical Sequence are additional. Their presence increases Value, but their absence does not cause drop-off.

### Tax Jobs

**Tax Jobs (налоговые работы)** are additional Jobs a person is FORCED to do because of problems with the Solution. Always a negative experience.

### Job properties in the graph

- **Frequency** — how often performed (matters for retention models)
- **Sequence** — order of execution (matters for conversion)
- **Virality** — performing the Job can yield cheap leads
- **Level** — the higher the level, the more strategically important

### Algorithm

1. **Take the top-level Job** (Big Job)
2. **Unpack the lower-level Jobs** — what must be done to perform the Big Job
3. **For each lower Job** unpack one more level (if needed)
4. **Mark the Critical Sequence** — which Jobs the Big Job cannot be done without
5. **Mark additional Jobs** — increase Value, but not critical
6. **For each Job note the current Solution and satisfaction**

---

## Response format

Respond in Russian. Template:

```
### Граф работ: [Большая работа]

**Сегмент:** [для кого]
**Текущее решение для Большой работы:** [какое]

#### Дерево работ

[Большая работа] ★
├── [Ядровая работа 1] ★ КРИТИЧЕСКАЯ
│   ├── [Малая работа 1.1] ★ КРИТИЧЕСКАЯ
│   ├── [Малая работа 1.2] ★ КРИТИЧЕСКАЯ
│   └── [Малая работа 1.3] — дополнительная
├── [Ядровая работа 2] ★ КРИТИЧЕСКАЯ
│   ├── [Малая работа 2.1] ★ КРИТИЧЕСКАЯ
│   └── [Малая работа 2.2] — дополнительная
├── [Ядровая работа 3] — дополнительная
│   └── [Малая работа 3.1]
└── [Ядровая работа 4] — дополнительная (вирусная)

★ = критическая последовательность

#### Критическая последовательность

| Порядок | Работа | Текущее решение | Проблемы | Удовлетворённость |
|-------|-----|------------------|----------|--------------|
| 1 | ... | ... | ... | низкая/средняя/высокая |
| 2 | ... | ... | ... | ... |

#### Дополнительные работы

| Работа | Текущее решение | Потенциал ценности |
|-----|------------------|-----------------|
| ... | ... | низкий/средний/высокий |

#### Налоговые работы (если есть)

| Работа | Вызвана какой проблемой | Раздражение |
|-----|-------------------------|-----------|
| ... | ... | низкое/среднее/высокое |

#### Возможности из графа

1. **Проблемы в критической последовательности:** [исправить в первую очередь]
2. **Работы, которые можно убить:** [упрощение]
3. **Работы, которые можно объединить:** [больше работ одним решением]
4. **Подняться к работе выше:** [стратегическая механика]

**Следующий шаг:** Сгенерировать механики ценности поверх графа — метод `value-mechanics`. Для сегментации — метод `segment-find`.
```
