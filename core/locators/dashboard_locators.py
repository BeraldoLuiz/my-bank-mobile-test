"""Locators do Dashboard/Home e Profile do app My Bank (cf.projectspro.bank/.ui.activities.MainActivity)."""

from appium.webdriver.common.appiumby import AppiumBy

_PACKAGE = "cf.projectspro.bank"

# Home / Dashboard
BUTTON_SEND_MONEY = (AppiumBy.ID, f"{_PACKAGE}:id/sendmoneynow")
BUTTON_ADD_MONEY = (AppiumBy.ID, f"{_PACKAGE}:id/add_money")
LABEL_NAME = (AppiumBy.ID, f"{_PACKAGE}:id/name")
LABEL_AMOUNT = (AppiumBy.ID, f"{_PACKAGE}:id/Amount")

# Navegação inferior
NAV_DASHBOARD = (AppiumBy.ID, f"{_PACKAGE}:id/navigation_home")
NAV_TRANSACTIONS = (AppiumBy.ID, f"{_PACKAGE}:id/navigation_dashboard")
NAV_PROFILE = (AppiumBy.ID, f"{_PACKAGE}:id/navigation_notifications")

# Profile
LABEL_PROFILE_NAME = (AppiumBy.ID, f"{_PACKAGE}:id/name_profile")
BUTTON_SIGNOUT = (AppiumBy.ID, f"{_PACKAGE}:id/signout")
