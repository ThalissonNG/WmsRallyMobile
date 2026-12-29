"""Serializa as operações de uma tela de separação, sem enfileirar bipagens."""
from functools import wraps
from threading import Lock

import flet as ft

# Limites de conexão e de espera por dados; não cancelam a execução no servidor.
REQUEST_TIMEOUT = (5, 20)


class SeparacaoGuard:
    def __init__(self, page, abas, atualizar):
        self.page = page
        self.abas = abas
        self.atualizar = atualizar
        self._lock = Lock()
        self._etapa = 0
        self._pendente = False
        self.campo_foco = None
        self.aviso = ft.Text(visible=False)
        self.btn_atualizar = ft.ElevatedButton(
            "Consultar pedido antes de continuar",
            visible=False,
            on_click=self._consultar,
        )

    def nova_etapa(self):
        # Eventos de campos substituídos não podem operar com quantidades antigas.
        self._etapa += 1
        self.campo_foco = None

    def _restaurar_foco(self):
        # O campo é montado enquanto as abas ainda estão desabilitadas.
        # autofocus não é reaplicado quando o bloqueio é removido.
        campo = self.campo_foco
        if not self._pendente and campo is not None and campo.page is self.page:
            campo.focus()

    def operacao(self, reconciliar=False, verificar_etapa=True):
        etapa = self._etapa

        def decorar(handler):
            @wraps(handler)
            def executar(*args, **kwargs):
                if not self._lock.acquire(blocking=False):
                    return
                try:
                    if self._pendente or (verificar_etapa and etapa != self._etapa):
                        return
                    self.abas.disabled = True
                    self.aviso.value = "Processando… Aguarde o resultado."
                    self.aviso.visible = True
                    self.page.update()
                    try:
                        return handler(*args, **kwargs)
                    except Exception as error:
                        print(f"Erro na operação de separação: {error}")
                        if reconciliar:
                            self._pendente = True
                            self.nova_etapa()
                            self.aviso.value = (
                                "Não foi possível confirmar o resultado. A operação pode ter "
                                "sido realizada no servidor. Não repita a bipagem; aguarde e "
                                "consulte o pedido para conferir as quantidades."
                            )
                            self.btn_atualizar.visible = True
                        else:
                            self.page.open(ft.SnackBar(content=ft.Text(
                                "Não foi possível validar o endereço. Confira o código informado."
                            )))
                finally:
                    self.abas.disabled = self._pendente
                    self.aviso.visible = self._pendente
                    try:
                        self.page.update()
                        self._restaurar_foco()
                    finally:
                        self._lock.release()
            return executar
        return decorar

    def _consultar(self, e):
        if not self._lock.acquire(blocking=False):
            return
        try:
            if not self._pendente:
                return
            self.btn_atualizar.disabled = True
            self.page.update()
            try:
                # Somente consulta: nunca reenvia a operação que falhou.
                self.atualizar()
            except Exception as error:
                print(f"Erro ao consultar pedido após falha: {error}")
                self.aviso.value = (
                    "Não foi possível consultar o pedido. Aguarde a conexão voltar e tente consultar novamente."
                )
            else:
                self._pendente = False
                self.abas.disabled = False
                self.btn_atualizar.visible = False
                self.aviso.value = "Pedido consultado. Confira as quantidades antes de continuar."
        finally:
            self.btn_atualizar.disabled = False
            try:
                self.page.update()
                self._restaurar_foco()
            finally:
                self._lock.release()
