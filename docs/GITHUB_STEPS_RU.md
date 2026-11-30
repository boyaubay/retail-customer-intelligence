# Загрузка проекта в GitHub: Windows + JupyterLab

### Один раз подготовить Git

Установи Git for Windows с https://git-scm.com/download/win, зарегистрируй GitHub и войди. Важно: **не публикуй** оригинальные большие CSV, токены Kaggle, `.venv` и SQLite. Их отсекает `.gitignore`.

### Шаги загрузки

1. Распакуй ZIP в `Documents/retail-customer-intelligence`.
2. Открой эту папку в проводнике Windows. В строке пути набери `powershell` и Enter.
3. На GitHub нажми **New repository**, назови `retail-customer-intelligence`, отметь Public, **не создавай README, .gitignore, LICENSE повторно**.
4. В PowerShell по очереди выполни:

```powershell
git init
git add .
git status
git commit -m "Complete retail analytics project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/retail-customer-intelligence.git
git push -u origin main
```

Вместо `YOUR_USERNAME` укажи свой логин. При необходимости GitHub попросит пройти вход через браузер. Ничего не вставляй в чат из секретных токенов.

5. Открой свой репозиторий. В корне должны быть README, notebook, `src/`, `sql/`, `dashboard/`, `tests/`. Набор `data/demo/` и `outputs/` **не появится**, потому что эти файлы генерируются у пользователя по инструкции.
6. В GitHub открой `notebooks/01_retail_customer_intelligence.ipynb`. Там уже записаны выполненные **демо**-графики, поэтому это видно без запуска Python.
7. Для изменений: `git add .`, затем `git commit -m "Update analysis"`, затем `git push`.

### JupyterLab

Внутри распакованной папки создай виртуальное окружение по корневому README, установи зависимости, запусти `jupyter lab`. Открой `notebooks/01_retail_customer_intelligence.ipynb`. `Kernel → Restart Kernel and Run All Cells` запускает анализ заново. Режим по умолчанию — искусственные данные. Для настоящих надо положить CSV в `data/raw/` и заменить переменную `DATA_MODE`.
