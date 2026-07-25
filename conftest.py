"""
Arquivo padrão do PyTest para definição de fixtures, onde as fixtures aqui definidas podem vir a ser utilizadas em todo
o projeto sem a necessidade de importá-las (o pytest as descobrirá automaticamente).
"""

import logging
import shutil
import subprocess
from os import environ, getenv
from pathlib import Path
from time import tzset

import allure
import pytest
from appium import webdriver
from appium.webdriver.appium_service import AppiumService
from dotenv import load_dotenv

from support.config.capabilities import Capabilities
from support.config.configurations import PRODUCT_NAME
from support.constants import APP_PACKAGE


def pytest_configure(config):
    """
    Hook de inicialização nativo do pytest que contém a chamada para todas as configurações prévias de execução dos
    testes.

    Args:
        config: retorna as configurações de execução do Pytest.
    """

    define_envs(config)
    tzset()


def define_envs(config):
    """
    Define as variáveis de ambiente utilizadas para configuração de execução dos testes.

    Args:
        config: Configurações de execução do Pytest.
    """

    environment = "stage" if not config.getoption("app_version") == "prod" else "prod"
    load_dotenv(".env.prod" if environment == "prod" else ".env")

    environ.update(
        {
            "ENVIRONMENT": environment,
            "TZ": "America/Sao_Paulo",
            "APP_PACKAGE": APP_PACKAGE[environment],
            "APP_PATH": load_app_path(environment),
        }
    )


def load_app_path(environment="stage"):
    """
    Retorna o caminho absoluto do arquivo .apk presente na pasta "app".

    Returns:
        str: Caminho absoluto do arquivo .apk.

    Raises:
        RuntimeError: Caso o arquivo .apk não seja encontrado.
    """
    app_dir = Path.cwd() / "app" / environment
    apk_files = list(app_dir.glob("*.apk"))

    if apk_files:
        return str(apk_files[0])

    raise RuntimeError("Não há nenhum arquivo .apk na pasta /app. Por favor, adicione um executável na pasta.")


def _adb_path():
    """Retorna o caminho do executável adb (ANDROID_HOME/platform-tools tem prioridade)."""
    android_home = getenv("ANDROID_HOME")
    if android_home:
        candidate = Path(android_home) / "platform-tools" / "adb"
        if candidate.exists():
            return str(candidate)
    return shutil.which("adb")


def _run_adb(adb, args):
    """Executa um comando adb, logando um aviso em caso de falha (não interrompe a suíte)."""
    try:
        subprocess.run([adb, *args], check=True, capture_output=True, text=True, timeout=15)
    except Exception as error:
        logging.warning(f"prepare_device: falha ao executar 'adb {' '.join(args)}': {error}")


@pytest.fixture(scope="session", autouse=True)
def prepare_device():
    """
    Prepara o aparelho físico/emulador antes da suíte para evitar falhas intermitentes:
    - mantém a tela acordada (evita o keyguard cobrir o app);
    - desabilita o autofill do sistema (remove o popup do Samsung Pass após submeter senha);
    - dispensa a tela de bloqueio, se estiver aparecendo.

    Os ajustes não persistem a reboot; por isso são reaplicados a cada execução da suíte.
    """
    adb = _adb_path()
    if not adb:
        logging.warning("prepare_device: adb não encontrado no PATH/ANDROID_HOME; pulando preparação do device.")
        return

    _run_adb(adb, ["shell", "svc", "power", "stayon", "true"])
    _run_adb(adb, ["shell", "settings", "put", "secure", "autofill_service", "null"])
    _run_adb(adb, ["shell", "wm", "dismiss-keyguard"])


@pytest.fixture(scope="function", autouse=True)
def driver_setup(prepare_device, auto_grant_permissions):
    """
    Configuração e inicialização do ambiente de execução da automação local.

    Args:
        prepare_device: garante que o aparelho foi preparado (stay-awake + autofill off) antes de abrir o app.
        auto_grant_permissions: habilita e desabilita as permissões nativas do dispositivo.

    Yields:
        AppiumDriver: A instância do Appium Driver.
    """

    environ["GRANT_PERMISSIONS"] = auto_grant_permissions

    driver = setup_local_driver()
    yield driver
    driver.quit()


@pytest.fixture(scope="session", autouse=True)
def appium_service():
    """
    Inicializa e finaliza o serviço do Appium para uso em testes automatizados em uma sessão de teste.

    Yields:
        AppiumService: Uma instância do serviço Appium que já está em execução.
    """
    service = AppiumService()
    service.start(args=["--address", "localhost", "-p", str(4723)], timeout_ms=20000)
    try:
        yield service
    finally:
        service.stop()


def setup_local_driver():
    """
    Retorna a instância do driver do Appium para execução local.

    Returns:
        instância do driver
    """
    return webdriver.Remote("http://localhost:4723", options=Capabilities.local())


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Cria o TestReport para cada uma das fases de execução do teste.

    Args:
        item: teste invocado.
        call: informação de resultado/exceção de um item invocado.

    Raises:
        RuntimeError: falha na criação do TestReport.
    """

    try:
        outcome = yield
        rep = outcome.get_result()
        setattr(item, "rep_" + rep.when, rep)
        setattr(item, "rep_exec_info", call.excinfo)
    except Exception as e:
        raise RuntimeError(f"TestReport error: {e}")


def pytest_addoption(parser):
    """
    Define as configurações de execução dos testes baseadas nos valores informados na CLI.

    Args:
        parser: objeto nativo do pytest para interação com a CLI.
    """

    parser.addoption(
        "--app-version",
        action="store",
        default="stage",
        choices=["stage", "debug", "prod"],
        help="Especifica a versão do aplicativo para testes. Opções válidas: stage, debug, prod.",
    )
    parser.addoption(
        "--allure",
        action="store_true",
        help="Gera os resultados do Allure (renderize localmente com 'allure serve').",
    )


@pytest.fixture(autouse=True)
def apply_allure_labels():
    """
    Fixture que aplica labels do Allure automaticamente a todos os testes para garantir que os testes em uma
    mesma suíte compartilhem as mesmas informações de organização e rastreabilidade de forma centralizada,
    sem a necessidade de repetir a aplicação desses labels em cada teste individual.

    A fixture é útil para centralizar configurações comuns de labels, mantendo os testes mais concisos e organizados.
    """

    allure.dynamic.label("Product", PRODUCT_NAME)
    allure.dynamic.epic("Android")


@pytest.fixture(scope="function")
def auto_grant_permissions(request):
    """
    Habilita e desabilita as permissões nativas do dispositivo, a partir do uso da marcação "deny_permission" nas
    funções de testes.

    Args:
        request: fixture nativa do pytest que fornece informações sobre a função
        de teste será/está em execução

    Returns:
        retorna "true" caso as permissões devam ser concedidas ou "false" se devem ser negadas.

    """

    return "false" if "deny_permissions" in request.node.keywords else "true"
