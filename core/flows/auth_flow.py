"""Jornadas de autenticação (cadastro, login, logout) do app My Bank."""

from dataclasses import dataclass
from time import time

from faker import Faker

from core.pages.dashboard_page import DashboardPage
from core.pages.login_page import LoginPage
from core.pages.signup_page import SignupPage

_faker = Faker("pt_BR")


@dataclass
class User:
    name: str
    email: str
    password: str


def generate_user():
    """Cria um usuário de teste único (e-mail com timestamp evita colisão entre execuções)."""
    return User(
        name=f"QA {_faker.first_name()}",
        email=f"qa.{int(time())}.{_faker.user_name()}@mybank.test",
        password="Test@1234",
    )


class AuthFlow:
    """Orquestra as pages de Login, Signup e Dashboard para compor jornadas de auth."""

    def __init__(self, driver):
        self.driver = driver
        self.login_page = LoginPage(driver)
        self.signup_page = SignupPage(driver)
        self.dashboard = DashboardPage(driver)

    def ensure_on_login(self):
        """
        Normaliza o estado para a tela de login. O app mantém a sessão entre execuções,
        então pode abrir direto no dashboard — nesse caso faz logout.
        """
        if self.login_page.is_displayed(timeout=12):
            return
        if self.dashboard.is_loaded(timeout=12):
            self.dashboard.sign_out()
        assert self.login_page.is_displayed(timeout=12), "Não foi possível chegar à tela de login"

    def register(self, user):
        """A partir da tela de login, cria uma nova conta (o app faz auto-login → dashboard)."""
        self.login_page.go_to_signup()
        self.signup_page.register(user.name, user.email, user.password)

    def login(self, user):
        """A partir da tela de login, autentica com as credenciais informadas."""
        self.login_page.login(user.email, user.password)

    def logout(self):
        """A partir do dashboard, faz logout (volta para a tela de login)."""
        self.dashboard.sign_out()
