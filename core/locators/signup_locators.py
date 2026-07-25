"""Locators da tela de Cadastro do app My Bank (cf.projectspro.bank/.ui.activities.Signup)."""

from appium.webdriver.common.appiumby import AppiumBy

_PACKAGE = "cf.projectspro.bank"

INPUT_NAME = (AppiumBy.ID, f"{_PACKAGE}:id/name_signup")
INPUT_EMAIL = (AppiumBy.ID, f"{_PACKAGE}:id/email_signup")
INPUT_PASSWORD = (AppiumBy.ID, f"{_PACKAGE}:id/pass_signup")
BUTTON_SIGNUP_NOW = (AppiumBy.ID, f"{_PACKAGE}:id/signup_now")
LINK_TO_LOGIN = (AppiumBy.ID, f"{_PACKAGE}:id/to_login_screen")
