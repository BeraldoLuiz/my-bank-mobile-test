# Automação de testes do app My Bank (demo)
<p id="sobre" align="center">

![Licença MIT](https://img.shields.io/badge/license-MIT-green)
![Idioma do projeto: Português](https://img.shields.io/badge/language-Portugu%C3%AAs-blue)
![Linguagem do projeto: Python](https://img.shields.io/badge/language-Python-yellow)

## 📌 Introdução<a id="introducao"></a>
Este projeto de automação de testes utiliza **Appium 2**, **Python** e **Poetry** para execução de testes **E2E mobile Android** (driver `uiautomator2`). O gerenciamento de versões do Python é feito via **pyenv** e o Node.js via **nvm** ou **Homebrew**.

Os testes seguem o padrão **Page Object Model** em 4 camadas (`core/locators → pages → flows → tests`) e a **execução é apenas local** (aparelho físico ou emulador via `adb`).

## 📑 Sumário
- [Introdução](#introducao)
- [Requisitos](#requisitos)
- [Configuração do Ambiente](#configuracao-do-ambiente)
  - [Pyenv](#pyenv)
  - [Poetry](#poetry)
  - [NVM](#nvm)
  - [Java JDK](#java-jdk)
  - [Android SDK](#android-sdk)
  - [Appium](#appium)
  - [Executando a Automação](#executando-a-automacao)
  - [Executando os Testes](#executando-os-testes)
  - [Execução Local](#execucao-local)
  - [Executando as Tarefas com o Invoke](#executando-as-terefas-com-o-invoke)

## 🛠 Requisitos<a id="requisitos"></a>
Antes de configurar o ambiente, assegure-se de ter os seguintes requisitos instalados:

- **Linux ou macOS**
- **Python** (versão gerenciada via `pyenv`)
- **Node.js** (via `nvm` ou `brew`)
- **Java JDK 17** (necessário para Appium e Android SDK)
- **Android SDK** (para execução de testes em Android)
- **Homebrew** (para instalação de dependências no macOS)
- **Aparelho Android físico** (com Depuração USB) **ou emulador**

## 📌 Configuração do Ambiente<a id="configuracao-do-ambiente"></a>
### 1️⃣ Pyenv (Gerenciador de Versões do Python) <a id="pyenv"></a>

#### Instalação

##### 📌 Linux

Instalando dependências necessárias:
```sh
sudo apt update
sudo apt install -y build-essential libssl-dev zlib1g-dev libbz2-dev \
    libreadline-dev libsqlite3-dev wget curl llvm libncurses5-dev \
    libncursesw5-dev xz-utils tk-dev liblzma-dev libssl-dev \
    libgdbm-dev libnss3-dev libsqlite3-dev libffi-dev liblzma-dev \
    zlib1g-dev
```

Instalando o PYENV:
```sh
curl -fsSL https://pyenv.run | bash
```
Cole o seguintes comandos no seu terminal caso você esteja utilizando o `~/.bashrc`:

```sh
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.bashrc
echo '[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.bashrc
echo 'eval "$(pyenv init - bash)"' >> ~/.bashrc
```

Ou o seguinte comando caso você esteja utilizando o `~/.zshrc`:
```sh
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo '[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init - zsh)"' >> ~/.zshrc
```

Recarregue o shell:
```sh
exec "$SHELL"
```

##### 📌 macOS
```sh
brew install pyenv
```
Configure o shell (caso use `zsh`):
```sh
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo 'export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init --path)"' >> ~/.zshrc
```

#### Utilizando o Pyenv

Listagem das versões disponíveis para instalação:
```sh
pyenv install -l
```

Instale uma versão específica do Python:
```sh
pyenv install 3.12.6
```

Definindo uma versão específica com a versão padrão do python:
```sh
pyenv global 3.12.6
```

Para confirmar que a instalação funcionou executamos o comando:

```sh
python --version
```

### 2️⃣ Poetry <a id="poetry"></a>

O poetry é o gerenciador de dependências e pacotes do python

#### Instalação

No terminal, execute o seguinte comando para baixar e instalar o Poetry:
```sh
curl -sSL https://install.python-poetry.org | python3 -
```

Por padrão, o Poetry será instalado no diretório `~/.local/bin/` para sistemas Linux e macOS, para adicioná-lo as variáveis de ambiente adicione as seguintes linhas no seu arquivo de Shell (`.bashrc` ou `.zshrc`)

```sh
export PATH="$HOME/.local/bin:$PATH"
```

#### Desativando criação automática de VENV (recomendado)

O poetry cria automaticamente VENVs por padrão, entretanto torna-se complexo fazer a manipulação desses dados, a menos que você saiba gerenciar muito bem, eu desencorajo o uso desse recurso

```sh
poetry config virtualenvs.create false
```

#### Instalando dependências do projeto

Navegue até a pasta do projeto e instale as dependências utilizando o poetry através da execução do comando:

```bash
poetry install
```


### 3️⃣ NVM (Gerenciador de Versões do Node.js) <a id="nvm"></a>

#### Instalação

##### 📌 Linux
```sh
curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.3/install.sh | bash
```
Recarregue o shell e instale a versão recomendada do Node.js:
```sh
exec "$SHELL"
```

Para adicionar as variáveis de ambiente abra o arquivo do shell (zshrc ou bashrc) e adicione o seguinte trecho:
```sh
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"  # This loads nvm
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"  # This loads nvm bash_completion
```

##### 📌 macOS

```sh
brew install nvm
```

Adicionando as variáveis de ambiente
```sh
mkdir ~/.nvm
echo 'export NVM_DIR="$HOME/.nvm"' >> ~/.zshrc
echo '[ -s "$(brew --prefix nvm)/nvm.sh" ] && . "$(brew --prefix nvm)/nvm.sh"' >> ~/.zshrc
exec "$SHELL"
```

#### Utilizando o NVM

Listando as versões disponíveis

```sh
nvm ls-remote
```

Instalando a última versão LTS (estável)

```sh
nvm install --lts
```

Listando as versões do node instaladas:

```sh
nvm ls
```

Colocando uma versão em uso (coloque a versão desejada no lugar de 20.17.0):

```sh
nvm alias default 20.17.0
```

### 4️⃣ Java JDK  <a id="java-jdk"></a>

Dado que utilizamos o Android e o Uiautomator nos nossos testes android precisamos baixar o Java JDK (kit de desenvolvimento para o ecossistema Java).

Versão recomendada: 17

#### Instalação do Java JDK

##### 📌 Linux

Instalação
```sh
sudo apt update
sudo apt install openjdk-17-jdk
```

Para configurar as variáveis de ambiente adicione as seguintes linhas ao seu arquivo ~/.bashrc (ou ~/.zshrc):
```sh
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH
```

##### 📌 Mac OS

Instalação
```sh
brew install openjdk@17
```

Para configurar as variáveis de ambiente adicione as seguintes linhas ao seu arquivo ~/.zshrc:
```sh
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
export PATH=$JAVA_HOME/bin:$PATH
```

### 5️⃣ Android SDK  <a id="android-sdk"></a>

Como dependência para o funcionamento do UiAutomator precisamos baixar o SDK do android (kit de desenvolvimento para o
ecossistema Android).

**Versão:** Aconselhamos sempre utilizar as versões mais recente e estáveis do Android Studio, já a versão do SDK
corresponde a versão do Android ao qual os testes precisam ser executados.

Há duas formas de instalar o Android SDK:

**Opção A — Command-line tools (macOS, mais leve, sem Android Studio — recomendado p/ aparelho físico):**
```sh
brew install --cask android-commandlinetools
# SDK fica em /opt/homebrew/share/android-commandlinetools
sdkmanager --sdk_root="/opt/homebrew/share/android-commandlinetools" "platform-tools"
```
Depois defina `ANDROID_HOME` para esse diretório (ver bloco de variáveis abaixo, ajustando o caminho).

**Opção B — Android Studio (GUI, necessário se for usar emulador):**

[Download Android Studio](https://developer.android.com/studio?hl=pt-br)

Após realizar o download e instalação, abra a aplicação e realize os seguintes passos:

1. Na tela de boas-vindas clique em "More Actions", um menu suspenso será exibido.
2. Selecione a opção "SDK Manager" para abrir as configurações do Android SDK.
3. Na aba SDK Platforms será exibida uma lista de versões de SDKs, selecione pelo menos uma versão (cada uma corresponde a uma versão do android).
4. Confira na mesma tela o diretório de armazenamento dos SDKs em "Android SDK Location" (armazene em algum lugar esse diretório, ele será utilizado para configurar a variável de ambiente ANDROID_HOME).
5. Clique em "Apply" e aguarde o download do SDK.
6. Após o download verifique que o status da versão baixada está como "Installed".

Para definir a variável de ambiente `$ANDROID_HOME` abra o seu arquivo .bashrc (ou .zshrc):

```sh
export ANDROID_HOME=$HOME/Library/Android/sdk
export PATH=$PATH:$ANDROID_HOME/tools:$ANDROID_HOME/platform-tools/:$ANDROID_HOME/build-tools/34.0.0
```

**Observações:**
Coloque a versão do build tools que estiver instalada em sua máquina


Para verificar se as variáveis foram configuradas corretamente
```sh
adb devices
```

### 6️⃣ Appium  <a id="appium"></a>

##### Instalação via NPM

> ⚠️ Use **Appium 2.x** (não o 3.x). O `appium-python-client` do projeto (4.5) é da era do Appium 2;
> o driver `uiautomator2` a partir da versão 7.x exige Appium 3. Versões confirmadas funcionando:
> **Appium 2.19.0 + uiautomator2 3.10.0** (inclusive em Android 16).

Com o Node instalado, instale o Appium 2:
```sh
npm install -g appium@^2
```

Para verificar se foi instalado corretamente
```sh
appium --version
```

##### Instalando o driver (Android)

Para trabalhar com automação Android instale o driver **UiAutomator2** compatível com o Appium 2:

```sh
appium driver install uiautomator2@3.10.0
```

Para validar a configuração do driver (Java, Android SDK, adb):
```sh
appium driver doctor uiautomator2
```

## 📌 Executando a automação<a id="executando-a-automacao"></a>

> 🗣️ As tasks utilitárias do `invoke` podem ser listadas com:
```sh
poetry run invoke --list
```

### 📌 Executando os testes  <a id="executando-os-testes"></a>

#### 📌 Execução local  <a id="execucao-local"></a>

1. Para executar local é necessário que o aparelho físico esteja conectado ao computador ou que o emulador esteja
inicializado.

   1. **Dispositivo físico**
      - O aparelho precisa está com o modo desenvolvedor habilitado (necessário pesquisar na internet como ativar esse
      modo, pois pode variar conforme o modelo do dispositivo) e a depuração USB ativa.
      - Conecte o aparelho ao computador através da conexão USB. Para confirmar que o aparelho foi reconhecido execute o
      comando no terminal e verifique se foi listado o seu aparelho.

          ```bash
          adb devices
          ```

   2. **Emulador**

      OBS: Caso já tenha configurado o emulador, pode direcionar para a etapa 2, se não prossiga com os passos a seguir:
      - Abra o android studio e na tela inicial clique sobre o link "More Actions", em seguida selecione a opção
      "Virtual Device Manager"
      - Clicando no botão "+" é possível criar um novo aparelho emulador (seguindo os passos exibidos em tela, na etapa
      de inserção do nome do dispositivo armazene o nome informado para utilizar na etapa seguinte).
      - Após criar um novo emulador é possível configurar para não ser necessário sempre que quiser iniciar-ló abrir o
      android studio. No arquivo .bashrc (ou .zshrc dependendo da configuração do seu terminal) do seu usuário adicione
      um alias, inserindo ao arquivo a linha:

        ```
        alias emulator='~/Library/Android/sdk/emulator/emulator -avd {nome_emulador}'
        ```

        Assim para iniciar o emulador basta executar no terminal o comando:

        ```bash
        emulator
        ```

2. Para executar a automação precisamos adicionar o arquivo `.apk` no diretório `app/stage/`. O `conftest` pega
automaticamente o primeiro `.apk` da pasta na execução local.

3. **Setup do aparelho de teste (Android físico):** os ajustes que evitam falhas intermitentes (manter a tela
acordada e desabilitar o autofill do Samsung Pass) são aplicados **automaticamente** pelo fixture `prepare_device`
no início da suíte. Você só precisa garantir os pré-requisitos físicos:

    - **Opções do desenvolvedor + Depuração USB** ativas e o computador autorizado (`adb devices` deve listar como `device`).
    - Recomendado **desativar o PIN/bloqueio de tela** no device dedicado a testes.
    - `adb` acessível no PATH (ou `ANDROID_HOME` definido).

    > **Por quê:** com a tela bloqueada, o `uiautomator` enxerga o keyguard e não o app, então o teste não acha os
    > elementos. O diálogo do Samsung Pass aparece após submeter senha e sobrepõe a tela. O fixture cuida dos dois.

4. Com o dispositivo conectado e o `.apk` no lugar, execute todos os cenários com:

    ```bash
   poetry run pytest
    ```

- Para executar apenas uma suíte de teste especifica ou apenas um caso de teste especifico acrescente o parâmetro `-k` a
chamada:

    ```bash
    poetry run pytest -k <nome_do_método_de_teste>
    ```

- Para executar a partir de um marcador específico acrescente o parâmetro `-m` a chamada
(markers disponíveis em `pytest.ini`: `smoke`, `login`, `only`, `deny_permissions`):

    ```bash
    poetry run pytest -m smoke
    poetry run pytest -m login
    ```

- Para executar com a reexecução automática dos cenários que falharem acrescente o parâmetro `--reruns` a chamada::

    ```bash
    poetry run pytest --reruns <quantidade_maxima_de_reexecuções_de_um_mesmo_teste_que_falhou>
    ```

#### 📌 Executando as terefas com o Invoke  <a id="executando-as-terefas-com-o-invoke"></a>

> ℹ️ A execução dos testes é **apenas local** (emulador ou aparelho físico via `adb`).
> A integração com BrowserStack foi removida; um device farm (gratuito) poderá ser adicionado no futuro.
> As tasks de Firebase/Slack/envault (infra corporativa herdada do framework original) também foram removidas.

##### 🧹 Limpando a pasta de apps
```sh
poetry run invoke clear-app-folder
```
Remove os `.apk` de `app/stage` e `app/prod`.

#### ℹ️ Informações adicionais
Para conhecer outras tasks e recursos utilize os comandos nativos do invoke. Os principais que podem auxiliá-lo são, para listar todas as tarefas:
```sh
poetry run invoke --list
```

E para saber os possíveis argumentos
```sh
poetry run invoke <nome_da_task> --help
```

Procure sempre utilizar argumentos que são nativos do invoke como o `--list` e o `--help`.


## 💡 Erros comuns

#### 📱 Nenhum arquivo .apk encontrado
A execução local exige um `.apk` na pasta `app/stage/`. Caso o `pytest` falhe no startup com
"Não há nenhum arquivo .apk na pasta /app", adicione o APK do app my-bank nesse diretório.

#### 📱 Testes falham achando elementos / aparece popup do Samsung Pass
O fixture `prepare_device` normalmente cuida disso (tela travando / autofill). Se ainda ocorrer,
verifique se o `adb` está acessível (o fixture loga um aviso quando não encontra) e, como fallback:
```bash
adb shell svc power stayon true
adb shell settings put secure autofill_service null
adb shell wm dismiss-keyguard   # emergência: tela travada
```

## 🎯 Conclusão
Este README fornece um guia completo para configurar e executar testes automatizados com **Appium**, **Python** e **Poetry**. Ele cobre o setup no **Linux e macOS**, garantindo compatibilidade e facilidade na execução dos testes.

Caso tenha dúvidas ou encontre problemas na configuração, verifique se todas as variáveis de ambiente estão corretamente configuradas!

🚀 **Bons testes!**
