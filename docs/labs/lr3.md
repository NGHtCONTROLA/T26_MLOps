# ЛР3. Предобработка данных и DVC-пайплайн

- Tag: [`lr3-v1`](https://github.com/haiksarg/T26_MLOps/releases/tag/lr3-v1), commit `5697780` в `main`.
- Итоговый PR: [#26](https://github.com/haiksarg/T26_MLOps/pull/26), review @Sheremgato.

## Распределение ролей

| Участник | Зона ответственности | Issue |
|---|---|---|
| @haiksarg | DVC, полный набор под DVC, `params.yaml`, стадия `validate`, CI, интеграция | [#23](https://github.com/haiksarg/T26_MLOps/issues/23) |
| @Sheremgato | Стадия `split` | [#24](https://github.com/haiksarg/T26_MLOps/issues/24) |
| @icy07 | Стадия `preprocess`, единые окончания строк (LF) | [#25](https://github.com/haiksarg/T26_MLOps/issues/25) |

## Выполненная работа

| Участник | Что сделано | PR | Review |
|---|---|---|---|
| @haiksarg | `dvc init`, полный набор через `dvc import-url` (md5 в `.dvc`), `params.yaml`, стадия `validate`, CI job `pipeline` (DVC с нуля) | [#26](https://github.com/haiksarg/T26_MLOps/pull/26) | @Sheremgato |
| @Sheremgato | Стратифицированное разделение train/test, тесты, карточка | [#27](https://github.com/haiksarg/T26_MLOps/pull/27) → [#28](https://github.com/haiksarg/T26_MLOps/pull/28) | @haiksarg, @icy07 |
| @icy07 | Импутация, масштабирование и one-hot, обученные только на train; LF в отчетах и CSV; тесты; карточка | [#29](https://github.com/haiksarg/T26_MLOps/pull/29) → [#30](https://github.com/haiksarg/T26_MLOps/pull/30) | @haiksarg |

Evidence cards: [@haiksarg](../evidence/lr3-haiksarg.md), [@icy07](../evidence/lr3-icy07.md), [@Sheremgato](../evidence/lr3-Sheremgato.md).

## Результат

- Пайплайн `validate → split → preprocess`, параметры в `params.yaml`.
- `dvc repro` воспроизводит `dvc.lock` байт в байт на Windows, macOS и Linux (CI).
- Проверка: `dvc update data/raw/housing.csv.dvc && dvc repro && dvc status`.

## Отклонения от задания

- Работа выполнена 19.10.2026 по методическим указаниям «Предобработка данных и DVC-пайплайн». Задание «Версионирование данных и воспроизводимые вычисления» появилось в репозитории преподавателя 20.10.2026.
- Из него не выполнены локальный DVC remote, две версии данных (v1, v2) и протокол восстановления. Полный набор подключен через `dvc import-url`, версия зафиксирована md5 в `.dvc` и SHA-256 в [data/README.md](../../data/README.md).
- Разделение выполняется до предобработки, чтобы исключить утечку.
