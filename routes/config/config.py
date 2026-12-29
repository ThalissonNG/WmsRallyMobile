from urllib.parse import urlsplit

import flet as ft

DEFAULT_SERVER_URL = "http://192.168.1.42:5000"
SERVER_URL_STORAGE_KEY = "wmsrallymobile.server_url"
API_PATH = "/wmsMobile"
server_url = DEFAULT_SERVER_URL
app_version = '1.10.4'
user_info = {}
colorVariaveis = {
    'botaoAcao': "#0366FF",
    'texto': "#ffffff",
    'textoPreto': "#000000",
    'bordarInput': "#0a0a0a",
    'icones': "#ffffff",
    'titulo': "#4f4ce5",
    'sucesso': "#10b650",
    'erro': "#ff0000",
    'restante': "#ffb300"
}


def normalize_server_url(value):
    if not isinstance(value, str):
        raise ValueError("Informe uma URL HTTP ou HTTPS válida.")

    address = value.strip()
    if any(char.isspace() or ord(char) < 32 for char in address) or any(
        char in address for char in ("\\", "?", "#")
    ):
        raise ValueError("Informe uma URL HTTP ou HTTPS válida.")

    try:
        parsed = urlsplit(address)
        valid_port = parsed.port != 0 and not parsed.netloc.endswith(":")
    except ValueError:
        raise ValueError("Confira o endereço e a porta do servidor.") from None

    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username is not None
        or not valid_port
    ):
        raise ValueError("Informe uma URL HTTP ou HTTPS válida.")

    if parsed.path.rstrip("/") not in ("", API_PATH):
        raise ValueError("Informe apenas o endereço do servidor ou a URL com /wmsMobile.")

    return f"{parsed.scheme}://{parsed.netloc}"


def get_base_url():
    return f"{server_url}{API_PATH}"


def load_server_url(page):
    global server_url
    try:
        saved_url = page.client_storage.get(SERVER_URL_STORAGE_KEY)
        server_url = normalize_server_url(saved_url) if saved_url else DEFAULT_SERVER_URL
    except Exception as error:
        print(f"Falha ao carregar o endereço do servidor: {error}")
        server_url = DEFAULT_SERVER_URL


def save_server_url(page, address):
    global server_url
    if not page.client_storage.set(SERVER_URL_STORAGE_KEY, address):
        raise RuntimeError("O Flet não confirmou que o endereço foi salvo.")
    server_url = address


def snack_bar(mensagem, bgcolor, color, page):
    snack = ft.SnackBar(
        content=ft.Text(
            mensagem,
            color="white"
        ),
        bgcolor=bgcolor
    )
    page.open(snack)
