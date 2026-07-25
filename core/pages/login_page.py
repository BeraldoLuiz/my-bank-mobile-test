"""Page da tela de Login do app My Bank."""

from core.locators import login_locators as locator
from support.screen_base import ScreenBase


class LoginPage(ScreenBase):
    def is_displayed(self, timeout=15):
        """Retorna True se a tela de login estiver visível (botão de login presente)."""
        return self.element_exists(locator.BUTTON_LOGIN, timeout=timeout)

    def is_login_button_displayed(self):
        """Retorna True se o botão de login estiver visível na tela."""
        return self.element_exists(locator.BUTTON_LOGIN, timeout=15)

    def get_login_button_text(self):
        """Retorna o texto exibido no botão de login."""
        return self.get_element_text(locator.BUTTON_LOGIN)

    def fill_email(self, email):
        self.fill_in(locator.INPUT_EMAIL, email)

    def fill_password(self, password):
        self.fill_in(locator.INPUT_PASSWORD, password)

    def tap_login(self):
        self._hide_keyboard_if_shown()
        self.click_element(locator.BUTTON_LOGIN)

    def go_to_signup(self):
        self._hide_keyboard_if_shown()
        self.click_element(locator.BUTTON_SIGNUP)

    def login(self, email, password):
        """Preenche as credenciais e submete o login."""
        self.fill_email(email)
        self.fill_password(password)
        self.tap_login()

    def _hide_keyboard_if_shown(self):
        """Fecha o teclado se estiver aberto (evita que ele cubra o botão)."""
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        except Exception:
            pass
