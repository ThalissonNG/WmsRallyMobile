import flet as ft
from routes.config import config


def configuracoes_page(page: ft.Page, navigate_to, header):
    def salvar_endereco(e):
        try:
            endereco = config.normalize_server_url(campo_endereco.value)
        except ValueError as error:
            campo_endereco.error_text = str(error)
            page.update()
            return

        campo_endereco.error_text = None
        try:
            config.save_server_url(page, endereco)
        except Exception as error:
            print(f"Falha ao salvar o endereço do servidor: {error}")
            config.snack_bar(
                "Não foi possível salvar o endereço.",
                config.colorVariaveis["erro"],
                config.colorVariaveis["texto"],
                page,
            )
            return

        campo_endereco.value = endereco
        config.snack_bar(
            "Endereço do servidor salvo.",
            config.colorVariaveis["sucesso"],
            config.colorVariaveis["texto"],
            page,
        )

    campo_endereco = ft.TextField(
        label="Endereço do servidor",
        value=config.server_url,
        helper_text="Inclua http:// ou https:// e a porta, se houver.",
        keyboard_type=ft.KeyboardType.URL,
        autofocus=True,
        on_submit=salvar_endereco,
    )
    login_button = ft.IconButton(
        icon=ft.Icons.HOME,
        tooltip="Voltar",
        on_click=lambda e: navigate_to("/login"),
    )
    app_bar_config = ft.AppBar(
        title=ft.Text("Configurações"),
        center_title=True,
        bgcolor=config.colorVariaveis["botaoAcao"],
        leading=login_button,
    )

    return ft.View(
        "/configuracoes",
        controls=[
            app_bar_config,
            ft.Container(height=20),
            campo_endereco,
            ft.ElevatedButton(text="Salvar", on_click=salvar_endereco),
        ],
    )
