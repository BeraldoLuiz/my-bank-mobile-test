"""Locators da tela de Login do app My Bank (cf.projectspro.bank/.ui.activities.Login)."""

from appium.webdriver.common.appiumby import AppiumBy

_PACKAGE = "cf.projectspro.bank"

LOGIN_TITLE = (AppiumBy.ID, f"{_PACKAGE}:id/loginlabel")
INPUT_EMAIL = (AppiumBy.ID, f"{_PACKAGE}:id/email")
INPUT_PASSWORD = (AppiumBy.ID, f"{_PACKAGE}:id/pass")
BUTTON_LOGIN = (AppiumBy.ID, f"{_PACKAGE}:id/login")
BUTTON_SIGNUP = (AppiumBy.ID, f"{_PACKAGE}:id/signup")
LINK_FORGOT_PASSWORD = (AppiumBy.ID, f"{_PACKAGE}:id/forgotPassword")
