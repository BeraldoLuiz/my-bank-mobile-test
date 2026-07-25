from os import getenv

from appium.options.android import UiAutomator2Options


class Capabilities:
    """Conjunto de parâmetros de configuração utilizados para iniciar uma sessão do Appium."""

    @staticmethod
    def local():
        """Conjunto de parâmetros de configuração utilizados para iniciar uma sessão local do Appium."""

        options = {
            "platformName": "Android",
            "appium:options": {
                "appPackage": getenv("APP_PACKAGE"),
                "appActivity": "cf.projectspro.bank.ui.activities.SplashScreen",
                "automationName": "UiAutomator2",
                "fullReset": False,
                "newCommandTimeout": 5000,
                "autoGrantPermissions": getenv("GRANT_PERMISSIONS"),
                "disableWindowAnimation": False,
                "app": getenv("APP_PATH"),
                "uiautomator2ServerInstallTimeout": 15000,
                "uiautomator2ServerLaunchTimeout": 15000,
            },
        }

        return UiAutomator2Options().load_capabilities(options)
