"""Jornada de login do app My Bank."""

import allure
import pytest

from core.flows.auth_flow import AuthFlow, User, generate_user
from core.pages.dashboard_page import DashboardPage
from core.pages.login_page import LoginPage


@pytest.mark.login
class TestLogin:
    @allure.title("Login com credenciais válidas leva ao dashboard")
    def test_login_with_valid_credentials(self, driver_setup):
        driver = driver_setup
        auth = AuthFlow(driver)
        user = generate_user()

        with allure.step("Garantir que a tela de login está sendo exibida"):
            auth.ensure_on_login()

        with allure.step("Registrar um novo usuário de teste"):
            auth.register(user)
            assert DashboardPage(driver).is_loaded(), "O cadastro não levou ao dashboard"

        with allure.step("Sair da conta para testar o login"):
            auth.logout()
            assert LoginPage(driver).is_displayed(), "O logout não voltou para a tela de login"

        with allure.step("Fazer login com o usuário criado"):
            auth.login(user)

        with allure.step("Validar que o dashboard carregou para o usuário correto"):
            dashboard = DashboardPage(driver)
            assert dashboard.is_loaded(), "O login não levou ao dashboard"
            assert dashboard.get_user_name() == user.name

    @allure.title("Login com senha inválida permanece na tela de login")
    def test_login_with_invalid_password(self, driver_setup):
        driver = driver_setup
        auth = AuthFlow(driver)
        user = generate_user()

        with allure.step("Registrar um usuário válido e sair"):
            auth.ensure_on_login()
            auth.register(user)
            assert DashboardPage(driver).is_loaded(), "O cadastro não levou ao dashboard"
            auth.logout()

        with allure.step("Tentar login com senha incorreta"):
            auth.login(User(name=user.name, email=user.email, password="SenhaErrada!99"))

        with allure.step("Validar que não entrou no dashboard e continua no login"):
            assert not DashboardPage(driver).is_loaded(timeout=6), "Senha inválida não deveria autenticar"
            assert LoginPage(driver).is_displayed(), "Deveria permanecer na tela de login"
