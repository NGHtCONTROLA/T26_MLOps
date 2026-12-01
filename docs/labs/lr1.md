# ЛР1. Репозиторий команды и воспроизводимая среда

- Tag: [`lr1-v1`](https://github.com/haiksarg/T26_MLOps/releases/tag/lr1-v1), commit `a9ccefc` в `main`.
- Команда: три участника. Пять ролей задания совмещены.

## Распределение ролей

| Участник | Роль | Issue |
|---|---|---|
| Саргсян Айк (@haiksarg) | Release lead, Repository administrator | [#1](https://github.com/haiksarg/T26_MLOps/issues/1) |
| Ильин Андрей (@icy07) | Environment engineer, Quality engineer | [#2](https://github.com/haiksarg/T26_MLOps/issues/2) |
| Шереметов Мурат (@Sheremgato) | Documentation and risk reviewer | [#3](https://github.com/haiksarg/T26_MLOps/issues/3) |

## Выполненная работа

| Участник | Что сделано | PR | Review |
|---|---|---|---|
| @haiksarg | Правила `main` (ruleset), шаблоны issue и PR, таблица ролей, экспорт правил, tag и Release | [#4](https://github.com/haiksarg/T26_MLOps/pull/4) | @Sheremgato, @icy07 |
| @icy07 | `.python-version`, проверенные команды установки в README, smoke-запуск в CI | [#6](https://github.com/haiksarg/T26_MLOps/pull/6) → [#7](https://github.com/haiksarg/T26_MLOps/pull/7) | @haiksarg |
| @Sheremgato | ADR 0001, CONTRIBUTING, CODEOWNERS | [#5](https://github.com/haiksarg/T26_MLOps/pull/5) → [#8](https://github.com/haiksarg/T26_MLOps/pull/8) | @haiksarg |

Evidence cards: [@haiksarg](../evidence/lr1-evidence-card-haiksarg.md) ([#9](https://github.com/haiksarg/T26_MLOps/pull/9)),
[@icy07](../evidence/lr1-evidence-card-icy07.md) ([#10](https://github.com/haiksarg/T26_MLOps/pull/10)),
[@Sheremgato](../evidence/lr1-evidence-card-Sheremgato.md) ([#11](https://github.com/haiksarg/T26_MLOps/pull/11) → [#12](https://github.com/haiksarg/T26_MLOps/pull/12)).

## Результат

- Ветки `main`, `adreyil` и `mourberg` защищены rulesets. В `main` можно попасть только через PR с одобрением и успешной проверкой `quality`.
- Tags `lr*` нельзя изменить или удалить (ruleset `lab-checkpoint-tags`).
- CI `quality` запускает Ruff, pytest и smoke-запуск с правом `contents: read`.
- Документы: [README](../../README.md), [CONTRIBUTING](../../CONTRIBUTING.md), [CODEOWNERS](../../CODEOWNERS), [ADR 0001](../adr/0001-project-boundaries.md), [правила веток](../evidence/lr1-branch-rules.md).

## Отклонения от задания

- Участники не приглашены коллабораторами. Они работают через forks и PR в свои ветки репозитория лида.
- Evidence cards влиты после tag `lr1-v1`, поэтому они есть в `main`, но не входят в сам tag.
