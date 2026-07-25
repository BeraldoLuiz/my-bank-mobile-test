# my-bank-mobile-test

Automação de testes E2E **mobile Android** do app **my-bank** (demo). Framework
reutilizado de um projeto de automação Android corporativo, com todo o conteúdo de
negócio removido — sobrou a infraestrutura, adaptada para o my-bank.

## Stack

Python 3.11+ (pyenv) · Poetry (`virtualenvs.create false`) · Appium **2.x** + driver
**uiautomator2 3.10.0** · Pytest · Allure (relatórios) · invoke (tasks).

**Execução: apenas local** (emulador ou aparelho físico via `adb`). O BrowserStack foi
removido; quando um device farm for adotado, será algum gratuito (a integração é adicionada
de novo aí — não recriar a do BrowserStack).

**Deps mantidas de propósito p/ testes de banco** (ainda sem uso, mas planejadas): `brutils`
(gerar CPF/CNPJ válidos), `brcode` (Pix copia-e-cola), `faker` (dados fake), `jsonschema`
(contrato de API), `pytest-xdist` (paralelismo futuro). Não remover sem checar o roadmap.

## Arquitetura — Page Object Model em 4 camadas

```
core/
├── locators/   → só o seletor: tuplas AppiumBy → INPUT_CPF = (AppiumBy.ID, "test_id_...")
├── pages/      → ações da tela; herdam de support/screen_base.ScreenBase; verbos de negócio
├── flows/      → jornadas reutilizáveis que orquestram várias pages (ex.: login completo)
└── tests/      → casos pytest com `with allure.step(...)` + asserções
support/        → infraestrutura (driver local, base HTTP, config, Allure, tasks)
```

**Regra do padrão** ao criar uma nova tela: `locator → page → flow → test`.
- **locator**: apenas o seletor.
- **page**: métodos com verbos de negócio usando os helpers do `ScreenBase`
  (ex.: `def fill_cpf(self, cpf): self.fill_in(locator.INPUT_CPF, cpf)`).
- **flow**: junta pages numa jornada.
- **test**: conta a história com `allure.step` + asserções. Precisa de `@allure.title`
  (fixtures em `conftest.py` dependem dele) e `@allure.suite`/`allure_label` na classe.

Jornadas já implementadas (4 testes verdes): smoke (`test_smoke.py`) e login completo
(`test_login.py` — cadastro → auto-login → logout → login). Telas mapeadas: Login, Signup,
Dashboard/Profile (locators + pages) orquestradas por `core/flows/auth_flow.py`.

## Infra reutilizável (não precisa mexer)

- `support/screen_base.py` — `ScreenBase`: ~30 helpers de interação (find/click/fill, swipe,
  gestos, permissões, clipboard, geolocalização, câmera).
- `support/services_base.py` — `ServiceBase`: base HTTP com retry para setup/teardown de API.
- `conftest.py` — fixtures: `driver_setup` (autouse, driver Appium local), `appium_service`
  (sobe/derruba o Appium local), ambientes `stage`/`prod`, marker `@pytest.mark.deny_permissions`,
  labels Allure.
- `tasks.py` — só a task `clear-app-folder` (limpa `.apk` da pasta `app/`). As tasks de
  Firebase/Slack/envault (infra corporativa herdada do framework original) foram removidas.

## Comandos

```bash
# Setup
poetry config virtualenvs.create false && poetry install
make install-pre-commit                 # black/flake8/isort no commit
npm install -g appium@^2 && appium driver install uiautomator2@3.10.0   # Appium 2.x (client é 4.5, era do Appium 2)

# Rodar testes (emulador ligado ou aparelho conectado — adb devices deve listar)
# Requer um .apk em app/stage/ — o conftest falha no startup sem ele.
poetry run pytest                                   # roda tudo (execução sempre local)
poetry run pytest -k <nome_do_teste>                # um teste
poetry run pytest -m smoke                          # por marker
poetry run pytest --reruns <n>                      # reexecuta os que falharem
poetry run invoke --list                            # todas as tasks

# Lint (line-length 120, isort profile black)
make lint
```

Opções de CLI do pytest (`conftest.py`): `--app-version` (`stage`|`debug`|`prod`, padrão
`stage`), `--allure`. Não há mais `--execution-mode` — a execução é sempre local.

## APK do app

Coloque o `.apk` **stage/debug** em `app/stage/`. O `conftest` pega automaticamente o
primeiro `.apk` da pasta `app/<environment>/` na execução local (`load_app_path`).

## Setup do aparelho de teste (Android físico)

**Automático:** o fixture `prepare_device` (session, autouse) em `conftest.py` roda no início
da suíte e aplica `svc power stayon true` (tela acordada), `settings put secure autofill_service
null` (remove o popup do Samsung Pass) e `wm dismiss-keyguard`. Localiza o `adb` via
`ANDROID_HOME/platform-tools` ou PATH; se o adb não existir, só loga um aviso e segue.

Então, na prática, **basta `poetry run pytest`**. O que resta é manual/físico:
- Aparelho com **Opções do desenvolvedor + Depuração USB** ativas e o computador autorizado
  (`adb devices` deve listá-lo como `device`).
- Recomendado **desativar o PIN/bloqueio de tela** no device dedicado a testes.
- Em terminal novo, garantir `JAVA_HOME`/`ANDROID_HOME`/PATH (já ficam no `~/.zshrc`), senão
  o fixture não acha o `adb`.

Fallback manual (se precisar aplicar sem rodar a suíte):
```bash
adb shell svc power stayon true
adb shell settings put secure autofill_service null
adb shell wm dismiss-keyguard   # emergência: tela travada
```

**Por quê:** com a tela bloqueada o `uiautomator` enxerga o keyguard, não o app → o teste
não acha os elementos. O diálogo de autofill do Samsung Pass aparece após submeter senha
(cadastro/login) e sobrepõe a tela.

## Estado do app (já configurado)

`APP_PACKAGE` = `cf.projectspro.bank`, `appActivity` = `cf.projectspro.bank.ui.activities.SplashScreen`
(app demo "My Bank" v4.6.287, pacote único). Comportamentos do app que moldam os testes:
- **Sessão persiste** (sobrevive a force-stop) → o `AuthFlow.ensure_on_login()` normaliza o estado.
- **Cadastro faz auto-login** → os testes de login criam a própria conta (self-contained).

Não há mais placeholders pendentes: package/activity reais, sem resquícios do framework de origem.

## Convenções

- CI é **GitHub** (o pipeline GitLab foi removido). Não recriar `.gitlab-ci.yml`.
- **Execução só local** — BrowserStack removido (conftest, tasks, capabilities, deps).
  Não reintroduzir; o device farm futuro será outro (gratuito).
- **Setup do device é automático** via fixture `prepare_device` (stay-awake + autofill off).
  Era a causa nº 1 de falha intermitente. Só precisa do aparelho conectado com depuração USB
  e do `adb` no PATH.
- Idioma do código/testes segue o existente: docstrings e mensagens em **português**.
- Nunca commitar segredos (tokens Allure, webhooks Slack) — usar `.env*` (ignorados)
  ou o gerenciador de segredos.
