"""Page do Dashboard/Home (e Profile) do app My Bank."""

from core.locators import dashboard_locators as locator
from support.screen_base import ScreenBase


class DashboardPage(ScreenBase):
    def is_loaded(self, timeout=20):
        """Retorna True se o dashboard (home) estiver carregado."""
        return self.element_exists(locator.BUTTON_SEND_MONEY, timeout=timeout)

    def get_user_name(self):
        """Retorna o nome do usuário exibido no card do dashboard."""
        return self.get_element_text(locator.LABEL_NAME)

    def open_profile(self):
        self.click_element(locator.NAV_PROFILE)

    def sign_out(self):
        """Abre o Profile e realiza o logout."""
        self.open_profile()
        self.click_element(locator.BUTTON_SIGNOUT)
