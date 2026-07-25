import requests
from tenacity import RetryError, retry, stop_after_delay, wait_fixed


class ServiceBase:
    """
    Classe base para as requisições HTTP rest.
    Elas podem ser usadas para envio de requisições GET, POST, PUT, DELETE e PATCH.
    Possui mecanismo de retry para lidar com falhas na requisição e manter a integridade do fluxo.
    """

    def __init__(self, base_url, headers={}) -> None:
        """
        Inicializa a classe ServiceBase com uma URL base e cabeçalhos opcionais.

        Args:
            base_url: URL base para as requisições.
            headers: Dicionário com os headers padrão das requisições (default={}).
        """
        self.session = requests.Session()
        self.base_url = base_url
        self.session.headers = headers

    def get(self, url, timeout=20, poll_time=2, connection_timeout=5, **kwargs):
        """
        Método responsável por enviar uma requisição GET para um endpoint especificado.

        Args:
            url: Endpoint da URL relativo à URL base.
            timeout: Tempo (em segundos) para o timeout da requisição (default=20).
            poll_time: Tempo (em segundos) de espera entre as tentativas (default=5).
            connection_timeout: Tempo (em segundos) para o timeout da conexão (default=5).
            **kwargs: Argumentos opcionais para a requisição GET.

        Returns:
            response: Resposta da requisição HTTP.

        Raises:
            RetryError: Caso o número máximo de tentativas seja atingido sem sucesso.
            Exception: Caso a requisição falhe após todas as tentativas.
        """

        @retry(stop=stop_after_delay(timeout), wait=wait_fixed(poll_time), reraise=True)
        def _request():
            response = self.session.get(f"{self.base_url}{url}", timeout=connection_timeout, **kwargs)
            assert response.status_code == 200, f"Status code: {response.status_code} | Esperado: 200\n{response.text}"
            return response

        try:
            return _request()
        except RetryError as e:
            raise Exception(f"get: Tempo execedido na tentativa de requisição do endpoint {url}.\nErro: {str(e)}")

    def post(
        self,
        url,
        json=None,
        timeout=20,
        poll_time=1,
        connection_timeout=5,
        expected_status_code=None,
        **kwargs,
    ):
        """
        Método responsável por enviar uma requisição POST para um endpoint especificado.

        Args:
            url: Endpoint da URL relativo à URL base.
            json: Dicionário contendo os dados JSON a serem enviados no corpo da requisição (default=None).
            timeout: Tempo (em segundos) para o timeout da requisição (default=20).
            poll_time: Tempo (em segundos) de espera entre as tentativas (default=1).
            connection_timeout: Tempo (em segundos) para o timeout da conexão (default=5).
            expected_status_code: Lista de códigos de status esperados (default=[200, 201, 204]).
            **kwargs: Argumentos opcionais para a requisição POST.

        Returns:
            response: Resposta da requisição HTTP.

        Raises:
            RetryError: Caso o número máximo de tentativas seja atingido sem sucesso.
            Exception: Caso a requisição falhe após todas as tentativas.
        """
        if expected_status_code is None:
            expected_status_code = [200, 201, 204]

        @retry(stop=stop_after_delay(timeout), wait=wait_fixed(poll_time), reraise=True)
        def _request():
            response = self.session.post(
                f"{self.base_url}{url}",
                json=json,
                timeout=connection_timeout,
                **kwargs,
            )

            assert response.status_code in expected_status_code, (
                f"Status code: {response.status_code} | Esperado: "
                f"{', '.join(map(str, expected_status_code))}\n{response.text}"
            )

            return response

        try:
            return _request()
        except RetryError as e:
            raise Exception(f"post: Tempo excedido na tentativa de requisição do endpoint {url}.\nErro: {str(e)}")

    def delete(self, url, timeout=20, poll_time=2, connection_timeout=5, **kwargs):
        """
        Método responsável por enviar uma requisição DELETE para um endpoint especificado.

        Args:
            url: Endpoint da URL relativo à URL base.
            timeout: Tempo (em segundos) para o timeout da requisição (default=20).
            poll_time: Tempo (em segundos) de espera entre as tentativas (default=5).
            connection_timeout: Tempo (em segundos) para o timeout da conexão (default=5).
            **kwargs: Argumentos opcionais para a requisição DELETE.

        Returns:
            response: Resposta da requisição HTTP.

        Raises:
            RetryError: Caso o número máximo de tentativas seja atingido sem sucesso.
            Exception: Caso a requisição falhe após todas as tentativas.
        """

        @retry(stop=stop_after_delay(timeout), wait=wait_fixed(poll_time), reraise=True)
        def _request():
            response = self.session.delete(f"{self.base_url}{url}", timeout=connection_timeout, **kwargs)
            assert response.status_code in (
                200,
                204,
            ), f"Status code: {response.status_code} | Esperado: 200 ou 204\n{response.text}"

            return response

        try:
            return _request()
        except RetryError as e:
            raise Exception(f"delete: Tempo execedido na tentativa de requisição do endpoint {url}.\nErro: {str(e)}")

    def patch(self, url, json=None, timeout=20, poll_time=2, connection_timeout=5, **kwargs):
        """
        Método responsável por enviar uma requisição PATCH para um endpoint especificado.

        Args:
            url: Endpoint da URL relativo à URL base.
            json: Dicionário contendo os dados JSON a serem enviados no corpo da requisição (default=None).
            timeout: Tempo (em segundos) para o timeout da requisição (default=20).
            poll_time: Tempo (em segundos) de espera entre as tentativas (default=5).
            connection_timeout: Tempo (em segundos) para o timeout da conexão (default=5).
            **kwargs: Argumentos opcionais para a requisição PATCH.

        Returns:
            response: Resposta da requisição HTTP.

        Raises:
            RetryError: Caso o número máximo de tentativas seja atingido sem sucesso.
            Exception: Caso a requisição falhe após todas as tentativas.
        """

        @retry(stop=stop_after_delay(timeout), wait=wait_fixed(poll_time), reraise=True)
        def _request():
            response = self.session.patch(f"{self.base_url}{url}", json=json, timeout=connection_timeout, **kwargs)
            assert response.status_code in [
                200,
                201,
                204,
            ], f"Status code: {response.status_code} | Esperado: 200 ou 201\n{response.text}"

            return response

        try:
            return _request()
        except RetryError as e:
            raise Exception(f"patch: Tempo execedido na tentativa de requisição do endpoint {url}.\nErro: {str(e)}")
