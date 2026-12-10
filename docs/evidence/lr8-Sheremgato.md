# Индивидуальная карточка сдачи ЛР8 — Шереметов Мурат

- **Студент, группа, команда, GitHub:** Шереметов Мурат Олегович, Т26УПМО-Т.МО41, команда №4, @Sheremgato.
- **Версии:** текущая проверенная версия кода — `ce2b3e85b9c13973abef5e6b4b596ecaed62fe2f`; исходная база `upstream/mourberg` — `f4d7857869767b4ba2406954b71250b473a3d7c4`. Работа и карточка находятся в [PR #79](https://github.com/haiksarg/T26_MLOps/pull/79): `feat/issue-77-ci-contract` → `haiksarg:mourberg`.
- **Роль и отличие от ЛР7:** ревьюер контракта и безопасности CI. В ЛР7 изменял жизненный цикл модели; в ЛР8 проверяю настройки GitHub Actions до выполнения дорогих jobs.
- **Issue и критерий:** [#77](https://github.com/haiksarg/T26_MLOps/issues/77), [пошаговая инструкция](https://github.com/haiksarg/T26_MLOps/issues/77#issuecomment-7491935401). Изменение инварианта workflow должно останавливать `quality` на шаге `Run tests`; корректная версия должна проходить CI.
- **Личный артефакт:** `tests/test_ci_contract.py`: 33 параметризованных случая. YAML разбирается через `yaml.safe_load`; ключ `on` учитывается также как `True`. Проверяется декларация workflow, а не поведение GitHub Actions; реальный run служит отдельным доказательством.
- **Поддержка Docker:** workflow копируется в quality-стадию, поскольку она тоже запускает эти тесты. В `.dockerignore` разрешён только `.github/workflows/ci.yml`; другие файлы `.github` исключены. Runtime workflow не получает. Проверки build context обновлены для отрицаний `!`.
- **Локальные проверки:** исходная версия — **386 passed**; первоначальные проверки CI — **416 passed**; после интеграции container gate — **419 passed**; после интеграции quality artifact и защиты от `continue-on-error` — **424 passed**. Ruff lint и проверка форматирования пройдены. Проверка контракта образца, соответствие сохранённой OpenAPI-схемы и smoke training первоначальной версии пройдены; MAE на образце **53722.5** не является оценкой качества на полном наборе. Одно прежнее предупреждение MLflow/SQLAlchemy сохранено.
- **Docker quality и runtime:** в [CI run 48555784754](https://github.com/haiksarg/T26_MLOps/actions/runs/48555784754) — **423 passed, 1 skipped** внутри сборки, Ruff и контракт полного набора пройдены, MAE **33411.2**. Пропущен только `tests/api/test_openapi.py:86`: сохранённый OpenAPI-файл исключён из build context вместе с `reports/`; в job quality этот тест проходит (всего **424 passed**). Все 33 проверки CI-контракта в образе прошли. Проверенный образ `mlops-housing-price:9859e98fa5d3607707492c037b642f99baae4e2c`, ID `sha256:29932af471a49f2f377c84fdecc1318fd2be88dd28407b5248f53f4be469c22d`; тег, checkout SHA и OCI revision совпадают. Compose дождался healthy, inspect завершился `OK`, smoke получил прогноз `446816.70966752135`; contract smoke версии 0.3.0 прошёл все 5 cases.
- **Локальная проверка чувствительности:** в отдельных копиях тесты отклонили удаление concurrency, статическую строку `github.ref`, замену на `github.ref_name`, право `contents: write`, сохранение checkout credentials и новый job с небезопасным checkout. Это не negative run GitHub Actions; рабочий workflow не изменялся.

## Заранее выбранный negative run

До внесения дефекта зафиксирован план:

1. Получить зелёный `pull_request` run рабочего PR.
2. Отдельным commit удалить весь блок `concurrency` из `.github/workflows/ci.yml`.
3. Ожидаемый первый упавший job — `quality`, step — **Run tests**.
4. Ожидаемый node ID — `tests/test_ci_contract.py::test_concurrency_groups_runs_by_ref`. Дополнительно должен упасть `tests/test_ci_contract.py::test_concurrency_cancels_stale_runs`.
5. Ожидаемый exit code pytest — **1**; `pipeline` и `container` должны быть пропущены из-за `needs: quality`.
6. Дождаться завершённого красного run, сохранить его URL, числовой ID, SHA и первую полезную ошибку. До этого исправление не отправлять: concurrency может отменить проверку.
7. Отдельным commit выполнить `git revert` дефекта, получить новый зелёный run.

**Фактическое выполнение 9 декабря 2026 года (`pull_request`, отдельные commits и runs):**

| Этап | Run ID и результат | Head ветки | Проверяемый merge SHA GitHub |
|---|---|---|---|
| До дефекта | [48352360303](https://github.com/haiksarg/T26_MLOps/actions/runs/48352360303), success | `1a11ef2c08a66094e557fadd380f86888fe7d7bf` | `07112d648b5c42a04279ea72b5ca63e12281ac33` |
| Удалён concurrency | [48353717473](https://github.com/haiksarg/T26_MLOps/actions/runs/48353717473), failure | `73368bf972db42d00d6222818205d21948ceffea` | `f64463a1a06c6d35e8c23f914c2175045645bb48` |
| Отдельный revert | [48354511924](https://github.com/haiksarg/T26_MLOps/actions/runs/48354511924), success | `4940bff953ff71fd9ad6d5adb21cf90070faacd4` | `37380805bfe058fbeb56af4a3d47b92c3e002f87` |

В красном run первым упал **quality → Run tests** (step 8), pytest вернул **1**: **2 failed, 417 passed**, без collection errors. Оба заранее названных node ID упали: `tests/test_ci_contract.py::test_concurrency_groups_runs_by_ref` и `tests/test_ci_contract.py::test_concurrency_cancels_stale_runs`. `pipeline` и `container` были **skipped** из-за `needs: quality`. В скачанном artifact `test-report` JUnit подтверждает 419 тестов, 2 failures и 0 errors; `validation-report` также сохранён.

Первая полезная ошибка из лога GitHub:

```text
AssertionError: concurrency.group должен разделять runs по выражению ${{ github.ref }}
2 failed, 417 passed, 1 warning in 23.90s
Process completed with exit code 1.
```

Причина — удалён блок, разделяющий runs по ref и отменяющий устаревшие проверки. Исправление выполнено командой `git revert 73368bf972db42d00d6222818205d21948ceffea` только после завершённого красного run: commit `4940bff` создан позже его окончания. Workflow восстановлен побайтно, локальные 28 проверок контракта снова прошли. Каждый run имеет attempt 1; отмена красного run и re-run того же SHA не использовались.

## Риски и проверки

| Риск | Проверка в `tests/test_ci_contract.py` |
|---|---|
| Неподходящее событие запуска или код из fork в привилегированном контексте | `test_workflow_has_expected_events`, `test_push_runs_only_on_main`, `test_pull_request_target_is_forbidden` |
| Токен получает запись в репозиторий | `test_workflow_token_only_reads_contents`, `test_jobs_cannot_grant_write_permissions` |
| Checkout оставляет учётные данные следующим steps | `test_checkout_does_not_persist_credentials` |
| Разные PR отменяют друг друга или старый run продолжает занимать runner | `test_concurrency_groups_runs_by_ref`, `test_concurrency_cancels_stale_runs` |
| Дорогая операция начинается до ранних проверок | `test_quality_gates_run_in_order`, `test_expensive_jobs_require_quality` |
| При падении теряется созданный отчёт | `test_reports_are_uploaded_even_after_failure` |
| Образ незаметно меняется под тегом `latest` | `test_image_references_do_not_use_latest` |
| Собранный образ нельзя связать с проверяемым commit | `test_container_build_tags_image_with_commit_sha` |
| Отчёты quality/container не связаны с запуском или хранятся дольше заданного срока | `test_artifact_names_include_run_id`, `test_artifacts_are_retained_for_14_days` |
| Падение проверки скрыто через continue-on-error | `test_jobs_and_steps_do_not_ignore_failures` |

**Инженерное решение и альтернатива:** тесты проверяют структуру YAML и имена шагов, а не полное равенство текстов. Поэтому перестановка ключей или комментарии не ломают контракт. Альтернатива с поиском строк не отличала бы декларацию от комментария. Реальная работа команд подтверждается запуском CI.

**Ограничение supply chain:** запрет `latest` не закрепляет digest базового образа и SHA actions. Используемые major-теги actions остаются подвижными; статические тесты также не доказывают отсутствие всех возможных утечек секретов.

## Artifact, интеграция и review

- **Интеграция container gate:** `upstream/mourberg` на commit `75e8d3bb92fa40375144b12651007c59a909f121` влит локальным merge `31a4973a70f5283e3b2586c8c4996fa17203e632`. Три проверки добавлены commit `6abafed4f86a185342434fd21011d98d507bbb86`: образ `mlops-housing-price:${{ github.sha }}` в `Build immutable image tag`, container artifact с `${{ github.run_id }}` и хранением 14 дней. SHA в `pull_request` — проверяемый merge commit GitHub, он может отличаться от head ветки.
- **Проверенный container artifact:** `container-reports-48555784754`, ID `16410672736`, хранение **14 дней**; создан `2026-12-10T13:27:36Z`, срок истечения `2026-12-24T13:27:34Z`. Скачаны и проверены свежие `container/ci-inspect.txt`, `container/ci-smoke.json`, `api/ci-contract-smoke.json`. В ZIP также остаются версионные `container/lr6-inspect.txt`, `container/lr6-smoke.json`, `api/lr7-contract-smoke.json` из репозитория. Pipeline сохраняет `pipeline-reports`.
- **Интеграция quality artifact:** по [комментарию лида](https://github.com/haiksarg/T26_MLOps/pull/79#issuecomment-7587065459) влит `upstream/mourberg` на `c6a9da64b2eb52c6cb30897467b4ef0f7ef97e1a` (интеграция #81 через #83), merge `8fddb04df255f31721685bc2c39e62c6cc615297`. Commit `ce2b3e85b9c13973abef5e6b4b596ecaed62fe2f` обобщает проверки имени с `github.run_id` и хранения 14 дней на оба jobs quality/container.
- **Замечание Андрея:** [комментарий](https://github.com/haiksarg/T26_MLOps/pull/79#discussion_r4837533309) учтён тестом `test_jobs_and_steps_do_not_ignore_failures`: `continue-on-error` должен отсутствовать или быть `false` у job и шагов. В отдельной копии прежние 28 проверок пропустили `continue-on-error: true` у Run tests, новые 33 обнаружили этот дефект. Также обнаружены статическое имя quality artifact, хранение 90 дней, continue-on-error у container job и pipeline step. В документации уточнено условие создания artifact: нужен хотя бы один созданный отчёт.
- **Проверенный quality artifact:** `ci-reports-48555784754`, ID `16410042819`, хранение **14 дней**; создан `2026-12-10T13:25:19Z`, истекает `2026-12-24T13:25:18Z`. Скачанный ZIP содержит ровно три файла: `validation/ci.json` — `passed=true`, 40 строк, 34 правила; `tests/ci.xml` — **424 tests, 0 failures, 0 errors, 0 skipped**; `openapi/ci-openapi.json` — версия **0.3.0**, схема совпадает с сохранённым `lr7-openapi.json`.
- **Review:** проверен [PR Кирилла #81](https://github.com/haiksarg/T26_MLOps/pull/81), head `51d4bfebc447fed2c53507aaa04cae464cd3c9c7`. Локально **386 passed**, Ruff lint/format без замечаний. В [зелёном run 48103374405](https://github.com/haiksarg/T26_MLOps/actions/runs/48103374405) все три jobs успешны; скачанный `ci-reports-48103374405` содержит `validation/ci.json` (`passed=true`, 40 строк), `tests/ci.xml` (386 тестов, 0 failures/errors), `openapi/ci-openapi.json` (0.3.0, совпадает с snapshot). В [красном run 48099079404](https://github.com/haiksarg/T26_MLOps/actions/runs/48099079404) первым упал `Validate data contract`, дорогие jobs пропущены; artifact содержит только JSON с `passed=false` и нарушением `type:housing_median_age`. Хранение 14 дней подтверждено настройкой и сроком истечения artifact. [Опубликованное Approve](https://github.com/haiksarg/T26_MLOps/pull/81#pullrequestreview-6264851572), [комментарий к docs/ci.md:72](https://github.com/haiksarg/T26_MLOps/pull/81#discussion_r4860064467): `always()` запускает upload, но без созданных отчётов artifact не появляется. Мой PR проверяет @icy07.
- **Использование ИИ и проверка:** ИИ использовался как вспомогательный инструмент при реализации и тестировании. Локальные результаты подтверждены pytest, Ruff и Docker; результаты CI фиксируются отдельно.

## Воспроизведение локальных проверок

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest -q tests/test_ci_contract.py tests/container/test_runtime_restrictions.py
python -m pytest -q
docker build --target quality --tag mlops-housing-price:lr8-ci-contract-check .
```

`dvc.lock`, данные и модель в состав работы не входят. Локальный образ проверяет рабочие файлы до commit; его тег не является доказательством GitHub commit.
