# ЛР2. Контракт данных и проверки качества

- Tag: [`lr2-v1`](https://github.com/haiksarg/T26_MLOps/releases/tag/lr2-v1), commit `227d5cb` в `main`.
- Итоговый PR: [#16](https://github.com/haiksarg/T26_MLOps/pull/16), review @Sheremgato.

## Распределение ролей

| Участник | Роль | Issue |
|---|---|---|
| @haiksarg | Contract engineer, Repository and documentation reviewer | [#13](https://github.com/haiksarg/T26_MLOps/issues/13) |
| @icy07 | Quality engineer | [#14](https://github.com/haiksarg/T26_MLOps/issues/14) |
| @Sheremgato | Data steward, Leakage reviewer | [#15](https://github.com/haiksarg/T26_MLOps/issues/15) |

## Выполненная работа

| Участник | Что сделано | PR | Review |
|---|---|---|---|
| @haiksarg | Образец `data/housing_sample.csv` (40 строк) и его происхождение, контракт `data/contract.json` 1.0.0, политика Git для данных, README | [#16](https://github.com/haiksarg/T26_MLOps/pull/16) | @Sheremgato |
| @icy07 | Валидатор `validate_data` (код 1 при нарушении, код 2 при ошибке контракта), отрицательные тесты, проверка данных в CI | [#18](https://github.com/haiksarg/T26_MLOps/pull/18) → [#20](https://github.com/haiksarg/T26_MLOps/pull/20), карточка [#22](https://github.com/haiksarg/T26_MLOps/pull/22) | @Sheremgato, @haiksarg |
| @Sheremgato | Карточка данных, стратегия разделения, список `FEATURES`, тест против утечки | [#17](https://github.com/haiksarg/T26_MLOps/pull/17) → [#19](https://github.com/haiksarg/T26_MLOps/pull/19), карточка [#21](https://github.com/haiksarg/T26_MLOps/pull/21) | @haiksarg, @icy07 |

Evidence cards: [@haiksarg](../evidence/lr2-haiksarg.md), [@icy07](../evidence/lr2-icy07.md), [@Sheremgato](../evidence/lr2-Sheremgato.md).

## Результат

- [Карточка данных](../data-card.md) и [контракт](../../data/contract.json): 33 правила, SHA-256 образца, JSON-отчет проверки.
- Отрицательные сценарии: возраст 53, нет цели, категория `DESERT`, поврежденный контракт.
- Разделение случайное со стратификацией по `median_income`, `random_state=42`. Преобразования обучаются только на train.

## Адаптация задания

- Задание написано для рейсов и классификации. Наш набор — California Housing, регрессия `median_house_value`.
- Хронологического времени события в наборе нет, поэтому разделение стратифицированное, а не по дате.
- Работа выполнена 13.10.2026 по методическим указаниям курса. Текущая версия задания появилась в репозитории преподавателя 20.10.2026.
