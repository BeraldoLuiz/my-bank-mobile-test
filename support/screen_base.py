import base64
import os
from operator import itemgetter
from time import sleep
from unicodedata import normalize

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import InvalidElementStateException, TimeoutException, WebDriverException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from tenacity import RetryError, retry, stop_after_delay, wait_fixed


class ScreenBase:
    """
    Classe base para as interações do aplicativo que fornece métodos auxiliares para encontrar
    e interagir com elementos da interface de usuário de forma consistente e reutilizável.
    """

    def __init__(self, driver):
        """
        Inicializa a classe ScreenBase com a instância do driver do Appium.

        Args:
            driver: Instância driver do Appium que será usada nos métodos da classe para interagir
            com a interface de usuário.
        """

        self.driver = driver

    def find_element(self, element, timeout=30):
        """
        Aguarda até que um elemento esteja presente e o retorna

        Args:
            element: localizador do elemento ao qual deseja identificar.
            timeout (default=30): tempo de espera para identificar o elemento.

        Returns:
            value: elemento identificado.

        Raises:
            TimeoutException: Quando o tempo para realizar uma busca é expirado
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            value = wait.until(EC.presence_of_element_located(element))
            return value
        except TimeoutException:
            raise TimeoutException(f"find_element: Tempo de espera excedido ao buscar pelo elemento {element}")

    def click_element(self, element, timeout=20, delay=0.5):
        """
        Método responsável por clicar em um elemento da tela.

        Args:
            element: mapeamento do elemento que será clicado (localizador ou WebElement).
            timeout: tempo de espera para identificar o elemento.
            delay: tempo de espera para aguardar a execução da ação
        """

        wait = WebDriverWait(self.driver, timeout)
        sleep(delay)
        value = wait.until(
            EC.element_to_be_clickable(element),
            f"click_element: Tempo de espera excedido ao buscar pelo elemento {element}",
        )
        value.click()

    def wait_element_not_be_visible(self, element, timeout=20):
        """
        Método responsável por identificar um elemento e aguardar até
        que ele não esteja presente na tela.

        Args:
            element: localizador do elemento ao qual deseja identificar.
            timeout (default=20): tempo de espera para identificar o elemento.

        Raises:
            TimeoutException: Caso o elemento continue presente na tela após o tempo definido
        """

        try:
            WebDriverWait(self.driver, timeout).until_not(EC.visibility_of_element_located(element))
        except TimeoutException:
            raise TimeoutException(f"wait_element_not_be_visible: O elemento {element} permanece sendo exibido na tela")

    def find_element_by_text(self, text, timeout=20):
        """
        Método responsável por identificar um elemento através do valor da propriedade text.

        Args:
            text: texto do elemento a ser identificado na tela.
            timeout (default=20): tempo de espera para identificar o texto.

        Returns:
            element: elemento identificado.

        Raises:
            TimeoutException: Quando o tempo para realizar uma busca é expirado
        """

        try:
            selector = f'new UiSelector().textContains("{text}").instance(0)'
            element = self.find_element((AppiumBy.ANDROID_UIAUTOMATOR, selector), timeout)
            return element
        except TimeoutException:
            raise TimeoutException(f"find_element_by_text: Não foi possível encontrar o texto: {text}")

    def wait_text_not_be_visible(self, text, timeout=20):
        """
        Método responsável por identificar um elemento e aguardar até
        que ele não esteja presente na tela.

        Args:
            element: mapeamento do elemento ao qual deseja identificar.
            timeout (default=20): tempo de espera para identificar o elemento.

        Raises:
            TimeoutException: Quando o tempo para realizar uma busca é expirado
        """
        try:
            selector = f"new UiSelector().textContains('{text}').instance(0)"
            self.wait_element_not_be_visible((AppiumBy.ANDROID_UIAUTOMATOR, selector), timeout)
        except TimeoutException:
            raise TimeoutException(f"wait_text_not_be_visible: O text {text} está presente na tela")

    def fill_in(self, element, value, timeout=20):
        """
        Método responsável pelo preenchimento de um campo com um determinado valor.

        Args:
            element: mapeamento do elemento que será preenchido.
            value: valor a ser inserido no campo.
            timeout (default=10): tempo de tolerância para aguardar o campo de input

        Raises:
            InvalidElementStateException: Caso o elemento da qual desejar preenchimento não aceite uma entrada de valor
        """

        try:
            field = self.find_element(element, timeout)
            field.send_keys(value)
        except InvalidElementStateException:
            raise InvalidElementStateException(
                f"fill_in: Não foi possível preencher o campo {element} com o valor {value}"
            )

    def hide_keyboard(self):
        """
        Este método é responsável por fechar o teclado nativo do android
        """
        self.driver.hide_keyboard()

    def wait_close_keyboard(self, timeout=5, poll_frequency=0.5):
        """
        Aguarda até que o teclado seja fechado.

        Args:
            timeout: Tempo máximo de espera (padrão=5).
            poll_frequency: Frequência de verificação em segundos (padrão=0.5).

        Raises:
            TimeoutException: Se o teclado não for fechado dentro do tempo limite.
        """
        try:
            wait = WebDriverWait(self.driver, timeout, poll_frequency)
            wait.until(lambda driver: not driver.is_keyboard_shown())
        except TimeoutException:
            raise TimeoutException("wait_close_keyboard: tempo excedido ao esperar o teclado sumir")

    def set_geolocation(self, latitude, longitude):
        """
        Este método é responsável por simular uma localização geográfica no dispostivo
        Args:
            latitude: Coordenada de latitude
            longitude: Coordenada de longitude
        Raises:
            WebDriverException: Caso não seja possível simular a localização no dispositivo
        """
        try:
            self.driver.set_location(latitude, longitude)
        except WebDriverException:
            raise WebDriverException("set_geolocation: Erro ao tentar simular a localização")

    def tap_in_element(self, element, timeout=20, duration=0.1):
        """
        Método responsável por simular o gesto de toque em um elemento da tela.

        Args:
            element: mapeamento do elemento que será clicado.
            timeout: tempo de espera para identificar o elemento.
            duration: Duração do clique em segundos (padrão=0.1)
        """
        element = self.find_element(element, timeout)

        center_x = element.location["x"] + element.size["width"] // 2
        center_y = element.location["y"] + element.size["height"] // 2

        finger = PointerInput(interaction.POINTER_TOUCH, "finger1")
        actions = ActionBuilder(self.driver, mouse=finger)

        actions.pointer_action.move_to_location(center_x, center_y)
        actions.pointer_action.pointer_down()
        actions.pointer_action.pause(duration)
        actions.pointer_action.pointer_up()
        actions.perform()

    def click_element_by_text(self, text, timeout=30):
        """
        Método responsável por clicar em um elemento identificado através do
        valor da propriedade text.

        Args:
            text: texto a ser buscado na tela.
            timeout: tempo de espera para identificar o elemento.
        """

        self.find_element_by_text(text, timeout).click()

    def check_text(self, element, expected_text, timeout=20, poll_frequency=0.5):
        """
        Verifica se o texto de um elemento corresponde ao texto esperado até que o tempo limite seja atingido.

        Args:
            element: Localizador do elemento a ser verificado.
            expected_text: Texto esperado no elemento.
            timeout: Tempo máximo de espera para que o elemento contenha o texto esperado (padrão=20).
            poll_frequency: Frequência de verificação em segundos (padrão=0.5).

        Raises:
            AssertionError: Se o texto do elemento estiver diferente do esperado.
            TimeoutException: Se o elemento não for encontrado dentro do tempo limite.
        """

        try:

            @retry(stop=stop_after_delay(timeout), wait=wait_fixed(poll_frequency), reraise=True)
            def _validate_text():
                element_text = self.get_element_text(element, timeout)
                if not normalize("NFKD", element_text.rstrip()) == normalize("NFKD", expected_text.rstrip()):
                    raise AssertionError(f"Texto incorreto: obtido '{element_text}', esperado '{expected_text}'")

            _validate_text()
        except RetryError:
            raise TimeoutException(
                f"check_text: O texto do elemento {element} nao corresponde ao esperado {expected_text}"
            )

    def check_clipboard_text(self, expected_text):
        """
        Este método é responsável por validar se o texto salvo na área de transferência do Android
        contém partes do texto esperado.

        Args:
            expected_text: O texto esperado que deve estar contido na área de transferência.

        Raises:
            Exception: Caso não haja nenhum texto na área de transferência
            AssertionError: Caso o texto da área de transferência seja diferente do esperado
        """

        try:
            clipboard = self.driver.get_clipboard_text()
        except Exception:
            raise Exception("Ocorreu um erro ao verificar a área de transferência.")

        if expected_text not in clipboard:
            raise AssertionError(f"O texto '{expected_text}' não foi encontrado no clipboard.")

    def element_exists(self, element, timeout=2):
        """
        Método responsável por verificar a existencia de um elemento na tela e seu status de visibilidade.

        Args:
            element: mapeamento do elemento que deve ser verificado.
            timeout (default 2): tempo máximo de espera para aguardar a exibição do elemento

        Returns:
            element_status: True se o elemento estiver visivel na tela e False caso não esteja.
        """

        try:
            self.find_element(element, timeout)
            return True
        except TimeoutException:
            return False

    def text_exists(self, text, timeout=2):
        """
        Método responsável por verificar a existencia de um texto na tela e seu
        status de visibilidade.

        Args:
            text: mapeamento do texto que será verificado.
            timeout (default 2): tempo máximo de espera para aguardar a exibição do texto

        Returns:
            True se o texto estiver visível na tela e False caso não esteja.
        """

        try:
            self.find_element_by_text(text, timeout).is_displayed()
            return True
        except TimeoutException:
            return False

    def swipe_screen(self, direction, swipe_size_percentage=20, duration=0.5):
        """
        Realiza um gesto de swipe (deslizar) na tela na direção especificada.

        Args:
            direction: Direção do swipe ('up', 'down', 'left', 'right').
            swipe_size_percentage: Tamanho percentual do swipe em relação ao tamanho da tela (padrão=20%).
            duration: Duração do swipe em segundos (padrão=0.5).

        Raises:
            ValueError: Se uma direção inválida for fornecida.
            WebDriverException: Se houver falha ao executar o gesto de swipe.
        """
        if direction not in ("up", "down", "left", "right"):
            raise ValueError(f"swipe_screen: Direção de swipe '{direction}' não suportada.")

        if not (10 <= swipe_size_percentage <= 90):
            raise ValueError(f"swipe_screen: O fator '{swipe_size_percentage}' deve estar entre 10 e 90.")

        factor = swipe_size_percentage / 100
        duration = int(duration * 1000)

        width, height = itemgetter("width", "height")(self.driver.get_window_size())

        coordinates = lambda: {
            "up": (width / 2, height * (0.5 + (factor / 2)), width / 2, height * (0.5 - (factor / 2)), duration),
            "down": (width / 2, height * (0.5 - (factor / 2)), width / 2, height * (0.5 + (factor / 2)), duration),
            "left": (width * (0.5 + (factor / 2)), height / 2, width * (0.5 - (factor / 2)), height / 2, duration),
            "right": (width * (0.5 - (factor / 2)), height / 2, width * (0.5 + (factor / 2)), height / 2, duration),
        }

        try:
            self.driver.swipe(*coordinates()[direction])
        except WebDriverException:
            raise WebDriverException("swipe_screen: Não foi possível realizar o gesto de deslizar")

    def swipe_inside_element(self, direction, element, swipe_size_percentage=20, duration=0.5):
        """
        Realiza um gesto de swipe dentro de um elemento específico.

        Args:
            direction: Direção do swipe ('up', 'down', 'left', 'right').
            element: Elemento dentro do qual o swipe será realizado.
            swipe_size_percentage: Tamanho percentual do swipe em relação ao tamanho do elemento (padrão=20%).
            duration: Duração do swipe em segundos (padrão=0.5).

        Raises:
            ValueError: Se uma direção inválida for fornecida ou se o percentual for inválido.
            WebDriverException: Se houver falha ao realizar o swipe.
        """

        if direction not in ("up", "down", "left", "right"):
            raise ValueError(f"swipe_inside_element: Direção de swipe '{direction}' não suportada.")

        if not (10 <= swipe_size_percentage <= 100):
            raise ValueError(f"swipe_inside_element: O fator '{swipe_size_percentage}' deve estar entre 10 e 100.")

        height, width, x, y = itemgetter("height", "width", "x", "y")(self.find_element(element).rect)

        center_x = x + (width / 2)
        center_y = y + (height / 2)

        swipe_distance_x = (width * (swipe_size_percentage / 100)) / 2
        swipe_distance_y = (height * (swipe_size_percentage / 100)) / 2
        duration_ms = int(duration * 1000)

        coordinates = lambda: {
            "up": (center_x, center_y + swipe_distance_y, center_x, center_y - swipe_distance_y, duration_ms),
            "down": (center_x, center_y - swipe_distance_y, center_x, center_y + swipe_distance_y, duration_ms),
            "left": (center_x + swipe_distance_x, center_y, center_x - swipe_distance_x, center_y, duration_ms),
            "right": (center_x - swipe_distance_x, center_y, center_x + swipe_distance_x, center_y, duration_ms),
        }

        try:
            self.driver.swipe(*coordinates().get(direction))
        except Exception as e:
            raise WebDriverException(f"Erro ao realizar o swipe: {e}")

    def swipe_to_element(
        self, direction, element, timeout=40, poll_frequency=2, swipe_size_percentage=20, duration=0.5
    ):
        """
        Desliza a tela na direção especificada até que um elemento seja encontrado.

        Args:
            direction: Direção do movimento ('up', 'down', 'left', 'right').
            element: Elemento a ser encontrado.
            timeout: Tempo máximo de espera.
            poll_frequency: Frequência das tentativas.
            swipe_size_percentage (float): Tamanho percentual do gesto de swipe com base no tamanho da tela (10% a 90%).
            duration: Duração do gesto swipe em segundos (padrão=0.5).

        Returns:
            bool: True se o elemento for encontrado.

        Raises:
            TimeoutException: Se o elemento não for encontrado dentro do tempo limite.
            bool: True se o elemento for encontrado.
        """

        if self.element_exists(element, poll_frequency):
            return True

        try:
            action = lambda self: {
                self.swipe_screen(direction, swipe_size_percentage, duration),
                self.driver.find_element(*element),
            }

            WebDriverWait(self, timeout, poll_frequency).until(action)

            return True
        except TimeoutException:
            raise TimeoutException(f"swipe_to_element: tempo excedido ao buscar pelo elemento {element}")

    def swipe_to_text(self, direction, text, timeout=40, poll_frequency=2):
        """
        Desliza a tela na direção especificada até que o texto seja encontrado.

        Args:
            direction: Direção do movimento de swipe.
            text: Texto a ser encontrado.
            timeout: Tempo máximo de espera.
            poll_frequency: Frequência das tentativas.

        Returns:
            True se o texto for encontrado.

        Raises:
            TimeoutException se o texto não for encontrado dentro do timeout.
        """
        if self.text_exists(text, poll_frequency):
            return True

        try:
            selector = f"new UiSelector().textContains('{text}').instance(0)"
            wait = WebDriverWait(self, timeout, poll_frequency)
            wait.until(
                lambda self: {
                    self.swipe_screen(direction),
                    self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector),
                }
            )
        except TimeoutException:
            raise TimeoutException(f"swipe_to_text: tempo excedido ao buscar pelo elemento com o texto {text}")

    def swipe_inside_element_to_target(
        self,
        direction,
        element_to_swipe,
        target_element,
        timeout=30,
        poll_frequency=2,
        swipe_size_percentage=30,
        duration=0.5,
    ):
        """
        Desliza dentro de um elemento específico até que um elemento-alvo seja encontrado.

        Args:
            direction: Direção do movimento de swipe.
            element_to_swipe: Elemento no qual o gesto de swipe será realizado.
            target_element: Elemento a ser encontrado.
            timeout: Tempo máximo de espera até o elemento-alvo ser encontrado (padrão=30).
            poll_frequency: Tempo de espera entre tentativas de swipe (padrão=2).
            swipe_size_percentage (float): Tamanho percentual do gesto de swipe com base
            no tamanho do elemento (padrão=30%).
            duration: Duração do swipe em segundos (padrão=0.5).

        Returns:
            bool: True se o elemento for encontrado dentro do tempo limite.

        Raises:
            TimeoutException: Se o elemento-alvo não for encontrado dentro do tempo esperado.
        """

        if self.element_exists(target_element, poll_frequency):
            return True

        try:
            action = lambda self: {
                self.swipe_inside_element(direction, element_to_swipe, swipe_size_percentage, duration),
                self.driver.find_element(*target_element),
            }
            WebDriverWait(self, timeout, poll_frequency).until(action)

            return True
        except TimeoutException:
            raise TimeoutException(
                f"swipe_inside_element_to_target: Elemento {target_element} não encontrado no tempo esperado."
            )

    def fill_keycode(self, keycode, element, timeout=20):
        """
        Responsável por inserir um caractere num campo em foco através de um Keycode passado pelo usuário

        args:
            keycode: código do caractere
            element: elemento a ser preenchido
            timeout (default=20): Tempo de espera para exibição do elemento a ser encontrado

        Raises:
            WebDriverException: Caso não seja possível a inserção dos Keycodes
        """

        self.click_element(element, timeout)

        try:
            self.driver.press_keycode(keycode)
        except WebDriverException:
            raise WebDriverException(f"fill_keycode: Não foi possível inserir o(os) keyscode(s) {keycode}")

    def press_back_button(self):
        """
        Este método é responsável por efetuar a ação de voltar nativo sistema
        """

        self.driver.back()

    def get_text_coordinates(self, text, timeout=20):
        """
        Este método é responsável por buscar por um texto e retornar
        as coordenadas do elemento na tela e o respectivo tamanho
        args:
            text: texto a ser procurado
            timeout (default=20): Tempo limite para executar a ação
        """
        coords = self.find_element_by_text(text, timeout).rect
        return coords

    def get_element_coordinates(self, element, timeout=20):
        """
        Este método é responsável por buscar por um elemento e retornar
        as coordenadas do elemento na tela e o respectivo tamanho
        args:
            element: elemento a ser procurado
            timeout (default=20): Tempo limite para executar a ação
        """
        element = self.find_element(element, timeout)
        return element.rect

    def click_by_coordinates(self, cord_x, cord_y):
        """
        Este método é responsável por tocar em uma coordenada específica na tela

        Args:
            cord_x: coordenada na tela correspondente ao eixo x (linha horizontal)
            cord_y: coordenada na tela correspondente ao eixo y (linha vertical)

        Raises:
            Exception: se houver algum erro no processo de tocar nas coordenadas
        """
        try:
            actions = ActionChains(self.driver)
            actions.w3c_actions = ActionBuilder(self.driver, mouse=PointerInput(interaction.POINTER_TOUCH, "touch"))
            actions.w3c_actions.pointer_action.move_to_location(x=cord_x, y=cord_y)
            actions.w3c_actions.pointer_action.click()
            actions.w3c_actions.perform()
        except Exception:
            raise Exception(f"Erro ao tentar tocar nas coordenadas x:{cord_x}, y:{cord_y}")

    def transfer_file_to_device(self, source_path, file_name):
        """
        Transfere um arquivo de mídia de um repositório local para o dispositivo

        Args:
            source_path: Local de origem do arquivo a ser transferido ao dispositivo
            file_name: Nome do arquivo a ser transferido ao dispositivo

        Raises:
            ValueError: Caso o caminho de origem do arquivo não exista
            IOError: Caso haja um erro ao enviar o arquivo para o dispostivo
        """

        file_path = os.path.join(source_path, file_name)
        if not os.path.exists(file_path):
            raise ValueError("transfer_file_to_device: O caminho do arquivo de origem é inválido ou não existe.")

        destination_path = f"/sdcard/Download/{file_name}"

        try:
            with open(file_path, "rb") as file:
                file_content_bytes = file.read()

            base64_content = base64.b64encode(file_content_bytes).decode("utf-8")

            self.driver.push_file(destination_path, base64_content)

        except Exception as e:
            raise IOError(f"Erro ao enviar o arquivo para o dispositivo: {e}")

    def grant_permissions(self, *permissions):
        """
        Este método utiliza o comando `mobile:changePermissions` do Appium para conceder
        dinamicamente as permissões especificadas ao aplicativo que está atualmente em foco.

        Args:
            permissions (list): Um número variável de argumentos do tipo string que representam
            as permissões a serem concedidas.

        Notes:
            Para consultar todas as permissões acesse:
            https://developer.android.com/reference/android/Manifest.permission
        """
        script = {
            "appPackage": os.getenv("APP_PACKAGE"),
            "permissions": permissions,
            "action": "grant",
        }

        try:
            self.driver.execute_script("mobile:changePermissions", script)
        except WebDriverException:
            raise WebDriverException("grant_permissions: Erro ao tentar alterar uma permissão")

    def get_system_version(self):
        """
        Retorna a versão do Android da qual estão sendo executados os testes

        Returns:
            float: versão da qual está sendo executado o teste
        """
        return float(self.driver.capabilities.get("platformVersion"))

    def get_current_package(self):
        """
        Retorna o pacote do aplicativo que está sendo executado

        Returns:
            str: pacote do aplicativo que está sendo executado"""
        return self.driver.current_package

    def get_element_text(self, element, timeout=30):
        """
        Aguarda até que um elemento esteja presente e retorna seu texto.

        Args:
            element: localizador do elemento ao qual deseja identificar.
            timeout (default=30): tempo de espera para identificar o elemento.

        Returns:
            str: texto do elemento identificado.

        Raises:
            TimeoutException: Quando o tempo para realizar uma busca é expirado.
        """
        try:
            value = self.find_element(element, timeout)
            return value.text
        except TimeoutException:
            raise TimeoutException(f"get_element_text: Tempo de espera excedido ao buscar pelo elemento {element}")

    def find_elements(self, element, timeout=30):
        """
        Aguarda até que pelo menos um elemento esteja presente e retorna uma lista de elementos encontrados.

        Args:
            element: localizador dos elementos que deseja identificar.
            timeout (default=30): tempo de espera para identificar os elementos.

        Returns:
            values: lista de elementos identificados.

        Raises:
            TimeoutException: Quando o tempo para realizar uma busca é expirado
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            values = wait.until(EC.presence_of_all_elements_located(element))
            return values
        except TimeoutException:
            raise TimeoutException(f"find_elements: Tempo de espera excedido ao buscar pelos elementos {element}")

    def paste_from_clipboard_into_input(self, element_locator, timeout=10):
        """
        Cola o texto da área de transferência no campo de input.

        Args:
            element_locator: tupla (by, value) para localizar o campo.
            timeout: tempo de espera até encontrar o campo.
        """
        clipboard_text = self.driver.get_clipboard_text()
        input_field = WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located(element_locator))
        input_field.click()

        input_field.send_keys(clipboard_text)

    def clear_input_text(self, element, timeout=5):
        """
        Limpa o texto presente em um campo de input.

        Args:
            element: localizador do elemento input.
            timeout: tempo de espera para identificar o elemento.

        Raises:
            TimeoutException: caso o campo não seja encontrado dentro do tempo definido.
            InvalidElementStateException: caso o campo esteja inacessível ou travado.
        """
        try:
            input_field = self.find_element(element, timeout)
            WebDriverWait(self.driver, timeout).until(EC.element_to_be_clickable(element))
            input_field.clear()

        except TimeoutException:
            raise TimeoutException(f"clear_input_text: Não foi possível localizar o input {element} em {timeout}s")
        except InvalidElementStateException:
            raise InvalidElementStateException(
                f"clear_input_text: O input {element} está em um estado inválido para edição"
            )
        except WebDriverException as e:
            raise WebDriverException(f"clear_input_text: Erro inesperado ao tentar limpar o campo: {str(e)}")
