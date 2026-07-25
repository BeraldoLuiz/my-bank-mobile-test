"""Testes de sanidade: valida que a automação abre o app My Bank e a tela de login carrega."""

import allure
import pytest

from core.pages.login_page import LoginPage


@pytest.mark.smoke
class TestSmoke:
    @allure.title("Sanidade: o app My Bank abre e a sessão do Appium é iniciada")
    def test_app_launches(self, driver_setup):
        driver = driver_setup
        assert driver.current_package == "cf.projectspro.bank", (
            f"Pacote em foco inesperado: {driver.current_package}"
        )

    @allure.title("Sanidade: a tela de login exibe o botão de login")
    def test_login_button_is_displayed(self, driver_setup):
        login_page = LoginPage(driver_setup)

        with allure.step("Verificar que o botão de login está visível"):
            assert login_page.is_login_button_displayed(), "Botão de login não apareceu na tela"

        with allure.step("Verificar o texto do botão de login"):
            assert login_page.get_login_button_text().upper() == "LOGIN"
