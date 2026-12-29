import importlib
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import flet as ft
import requests


ITEM = [1, 100, 'FAB', 'Produto', 2, 0, 2, 2, 10, 1, 1, 1, 1, 1, 1, None]


def response(data=None, status=200):
    result = Mock(status_code=status)
    result.json.return_value = data or {'data': ITEM, 'resumo': [], 'message': 'OK'}
    return result


class BipagemTest(unittest.TestCase):
    def montar(self, suffix):
        module = importlib.import_module(f'routes.separarPedido{suffix}')
        page = SimpleNamespace(update=Mock(), open=Mock())
        view = getattr(module, f'separar_pedido_{suffix.lower()}')(
            page, Mock(), ft.Text('Header'), {'numped': 123}
        )
        tabs = view.controls[-1]
        endereco = tabs.tabs[0].content.controls[-2]
        endereco.value = '10'
        endereco.on_submit(None)
        controls = tabs.tabs[0].content.controls
        return page, view, tabs, controls[5], controls[6], controls[-1]

    def test_descarta_simultaneas_e_eventos_antigos(self):
        for suffix in ('Var', 'Dist'):
            with self.subTest(tela=suffix):
                entered, release = threading.Event(), threading.Event()
                def get(url, params, timeout):
                    if 'codbarra' in params:
                        entered.set()
                        if not release.wait(3):
                            raise AssertionError('Teste não liberou a requisição')
                    return response()
                with patch('requests.get', side_effect=get) as req, \
                     patch('requests.patch') as skip, patch('requests.post') as finish:
                    page, view, tabs, field, button, skip_button = self.montar(suffix)
                    field.value = '789'
                    worker = threading.Thread(target=field.on_submit, args=(None,))
                    worker.start()
                    try:
                        self.assertTrue(entered.wait(2))
                        self.assertTrue(tabs.disabled)
                        button.on_click(None)
                        skip_button.on_click(None)
                        tabs.tabs[2].content.controls[-1].on_click(None)
                        self.assertEqual(req.call_count, 2)  # consulta inicial + bipagem
                        skip.assert_not_called()
                        finish.assert_not_called()
                    finally:
                        release.set()
                        worker.join(3)
                    self.assertFalse(worker.is_alive())
                    self.assertFalse(tabs.disabled)
                    self.assertEqual(req.call_count, 3)  # inclui atualização após baixa
                    button.on_click(None)  # controle substituído
                    self.assertEqual(req.call_count, 3)
                    current = tabs.tabs[0].content.controls[5]
                    current.value = '789'
                    current.on_submit(None)  # próxima bipagem legítima
                    self.assertEqual(req.call_count, 5)

    def test_timeout_exige_consulta_sem_reenviar_baixa(self):
        for suffix in ('Var', 'Dist'):
            with self.subTest(tela=suffix), patch('requests.get') as req:
                req.return_value = response()
                page, view, tabs, field, button, _ = self.montar(suffix)
                field.value = '789'
                req.side_effect = requests.Timeout('Sem resposta')
                field.on_submit(None)
                self.assertTrue(tabs.disabled)
                self.assertTrue(view.controls[-2].visible)
                button.on_click(None)
                self.assertEqual(req.call_count, 2)
                view.controls[-2].on_click(None)  # consulta também falha
                self.assertTrue(tabs.disabled)
                req.side_effect = None
                view.controls[-2].on_click(None)
                self.assertFalse(tabs.disabled)
                self.assertNotIn('codbarra', req.call_args.kwargs['params'])
                self.assertEqual(page.open.call_count, 1)  # somente validação do endereço
                button.on_click(None)
                self.assertEqual(req.call_count, 4)

    def test_foco_no_campo_atual_apos_desbloquear(self):
        for suffix in ('Var', 'Dist'):
            with self.subTest(tela=suffix), patch('requests.get') as req:
                req.return_value = response()
                page, view, tabs, field, _, _ = self.montar(suffix)
                focused = []

                def montar_campos():
                    for control in tabs.tabs[0].content.controls:
                        if isinstance(control, ft.TextField):
                            control.page = page

                def registrar_foco(control):
                    self.assertFalse(tabs.disabled)
                    focused.append(control)

                page.update.side_effect = montar_campos
                with patch.object(ft.TextField, 'focus', autospec=True,
                                  side_effect=registrar_foco):
                    field.value = '789'
                    field.on_submit(None)
                    current = tabs.tabs[0].content.controls[5]
                    self.assertIs(focused[-1], current)
                    self.assertIsNot(current, field)
                    focused.clear()
                    req.side_effect = requests.Timeout('Sem resposta')
                    current.on_submit(None)
                    self.assertEqual(focused, [])
                    req.side_effect = None
                    view.controls[-2].on_click(None)
                    self.assertIs(focused[-1], tabs.tabs[0].content.controls[-2])

    def test_conclusao_sem_itens_nao_reutiliza_controle_antigo(self):
        for suffix in ('Var', 'Dist'):
            with self.subTest(tela=suffix), patch('requests.get') as req:
                req.return_value = response()
                _, _, tabs, field, button, _ = self.montar(suffix)
                req.side_effect = [response(status=202), response({'data': [], 'resumo': None})]
                field.on_submit(None)
                self.assertIn('Todos os itens', tabs.tabs[0].content.controls[0].value)
                self.assertFalse(tabs.disabled)
                button.on_click(None)
                self.assertEqual(req.call_count, 3)


if __name__ == '__main__':
    unittest.main()
