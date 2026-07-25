"""Page da tela de Cadastro do app My Bank."""

from core.locators import signup_locators as locator
from support.screen_base import ScreenBase


class SignupPage(ScreenBase):
    def is_displayed(self, timeout=15):
        """Retorna True se a tela de cadastro estiver visível."""
        return self.element_exists(locator.BUTTON_SIGNUP_NOW, timeout=timeout)

    def register(self, name, email, password):
        """Preenche o formulário de cadastro e submete."""
        self.fill_in(locator.INPUT_NAME, name)
        self.fill_in(locator.INPUT_EMAIL, email)
        self.fill_in(locator.INPUT_PASSWORD, password)
        self._hide_keyboard_if_shown()
        self.click_element(locator.BUTTON_SIGNUP_NOW)

    def _hide_keyboard_if_shown(self):
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        except Exception:
            pass
