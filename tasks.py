"""
Contém tasks construídas a partir biblioteca invoke, um pacote que simplifica o processo de execução de comandos do
shell, gerenciamento de tarefas e automação de tarefas repetitivas. Fornecendo uma interface limpa para definir e
executar tarefas a partir da linha de comando.
"""

import logging
from os import remove
from pathlib import Path

import dotenv
from invoke import task

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S")


@task()
def clear_app_folder(c, environment="stage,prod"):
    """
    Limpa a pasta de aplicativos removendo todos os arquivos .apk.

    Args:
        c (context): Contexto de invocação.
        environment (str, opcional): Ambiente do aplicativo (prod ou stage).
    """

    for env in environment.split(","):
        validate_environment(env)

        filelist = apk_files_in_app_directory(env)
        logging.info(f"Será(ão) removido(s) {len(filelist)} arquivo(s) do diretório app")

        for file in filelist:
            remove(file)

        logging.info(f"{len(filelist)} arquivo(s) removido(s) do diretório app/{env}")


def apk_files_in_app_directory(environment):
    """
    Lista todos os arquivos APK armazenados no diretório /app

    Returns:
        list(Path): todos os arquivos com extensão .apk armazenados no diretório /app
    """
    app_dir = Path.cwd() / "app" / environment
    return list(app_dir.glob("*.apk"))


def validate_platform(platform):
    """
    Verfica se a plataforma passada como arugmento é valida

    Args:
        platform: sistema operacional escolhido (válidos "android" ou "ios")
    """
    if platform.lower() not in ["android", "ios"]:
        raise RuntimeError(f'A plataforma "{platform}" é inválida, por favor use "android" ou "ios"')


def validate_environment(environment):
    """
    Verfica se o ambiente passado como arugmento é valido

    Args:
        environment: ambiente escolhido (válidos "stage" ou "prod")

    Raises:
        RuntimeError: Caso o ambiente seja inválido
    """

    if environment.lower() not in ["stage", "prod"]:
        raise RuntimeError(f'O ambiente "{environment}" é inválido, por favor use "stage" ou "prod"')


def load_dotenv(environment):
    """
    Carrega as variáveis de ambiente do arquivo .env
    """
    validate_environment(environment)

    env_file = ".env" if environment == "stage" else ".env.prod"
    dotenv.load_dotenv(env_file)

    return env_file
