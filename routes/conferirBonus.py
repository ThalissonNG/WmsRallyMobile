import flet as ft
import requests
from routes.config.config import get_base_url, colorVariaveis, user_info

def conferir_bonus(page, navigate_to, header, arguments):
    matricula = user_info.get("matricula")
    codfilial = user_info.get("codfilial")
    numbonus = arguments.get("numbonus", "N/A")

    itens_bonus_cache = []
    resumo_bonus_cache = []
    codigos_bonus = set()

    # dados_bonus = []
    print(f"Tela de conferir bonusMatricula: {matricula} - Codfilial: {codfilial} - Numbonus: {numbonus}")

    tab_itens_container = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, controls=[])
    tab_resumo_container = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, controls=[])

    campo_pesquisa_itens = ft.TextField(
        label="Pesquisar",
        on_change=lambda e: aplicar_filtro_itens(e),
    )

    campo_pesquisa_resumo = ft.TextField(
        label="Pesquisar",
        on_change=lambda e: aplicar_filtro_resumo(e),
    )
    def snackbar(mensagem, bgcolor, page):
        snack = ft.SnackBar(
            content=ft.Text(
                mensagem,
                color="white"
            ),
            bgcolor=bgcolor)
        page.open(snack)

    def atualizar_produtos_bonus_cache(itens, resumo):
        itens_bonus_cache.clear()
        itens_bonus_cache.extend(itens or [])
        resumo_bonus_cache.clear()
        resumo_bonus_cache.extend(resumo or [])
        codigos_bonus.clear()

        for item in itens_bonus_cache:
            if len(item) > 2 and item[2] is not None:
                codigos_bonus.add(str(item[2]))

        for item in resumo_bonus_cache:
            if len(item) > 0 and item[0] is not None:
                codigos_bonus.add(str(item[0]))

    def buscar_dados_bonus(numbonus):
        try:
            response = requests.post(
                f"{get_base_url()}/conferir_bonus",
                json={
                    "numbonus": numbonus,
                    "action": "buscar_itens"
                },
            )

            if response.status_code == 200:
                resposta = response.json()
                itens_bonus = resposta.get("itens_bonus") or []
                itens_bonus_etiqueta = resposta.get("itens_bonus_etiqueta") or []
                atualizar_produtos_bonus_cache(itens_bonus, itens_bonus_etiqueta)
                return itens_bonus_cache, resumo_bonus_cache
            else:
                resposta = response.json()
                mensagem = resposta.get("message")
                snackbar(mensagem, colorVariaveis['erro'], page)
        except Exception as exc:
            print("Erro na requisição (buscarItens):", exc)

    def atualizar_tabs():
        print("Atualizando tabs")
        itens, resumo = buscar_dados_bonus(numbonus)
        # print(f"resumo: {resumo}")
        # Atualiza aba Itens
        tab_itens_container.controls.clear()
        tab_itens_container.controls.append(campo_pesquisa_itens)
        # tab_itens_container.controls = [construir_itens(item) for item in itens]
        tab_itens_container.controls[:] = [campo_pesquisa_itens] + [construir_itens(item) for item in itens]
        # Atualiza aba Resumo
        tab_resumo_container.controls.clear()
        tab_resumo_container.controls.append(campo_pesquisa_resumo)
        tab_resumo_container.controls[:] = [campo_pesquisa_resumo] + [construir_resumo(item) for item in resumo]
        # tab_resumo_container.controls = [construir_resumo(item) for item in resumo]
        page.update()

    def aplicar_filtro_itens(e: ft.ControlEvent):
        item, resumo = buscar_dados_bonus(numbonus)
        q = (e.control.value or "").strip().lower()

        if not q:
            filtrados = item
        else:
            def match(item):
                codprod = str(item[2]).lower()
                codfab  = str(item[3]).lower()
                return (q in codprod) or (q in codfab)

            filtrados = [it for it in item if match(it)]

        tab_itens_container.controls[:] = [tab_itens_container.controls[0]] + [
            construir_itens(item) for item in filtrados
        ]
        page.update()

    def aplicar_filtro_resumo(e: ft.ControlEvent):
        item, resumo = buscar_dados_bonus(numbonus)
        q = (e.control.value or "").strip().lower()

        if not q:
            filtrados = resumo
        else:
            def match(resumo):
                codprod = str(resumo[0]).lower()
                codfab = str(resumo[1]).lower()
                return (q in codprod) or (q in codfab)
            filtrados = [it for it in resumo if match(it)]

        tab_resumo_container.controls[:] = [tab_resumo_container.controls[0]] + [
            construir_resumo(item) for item in filtrados
        ]
        page.update()
    def construir_itens(item):
        if item[6] == 0:
            corfundo = None
            cortexto = None
        elif item[6] ==item[5]:
            corfundo = colorVariaveis['sucesso']
            cortexto = ft.Colors.BLACK
        elif item[6] < item[5]:
            corfundo = colorVariaveis['restante']
            cortexto = ft.Colors.BLACK
        elif item[6] > item[5]:
            corfundo = colorVariaveis['erro']
            cortexto = ft.Colors.WHITE
        return ft.Container(
            bgcolor=corfundo,
            padding=10,
            expand=True,
            content=ft.Column(
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text("codprod", weight="bold", color=cortexto),
                                    ft.Text(str(item[2]), color=cortexto),
                                ]
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text("codfab", weight="bold", color=cortexto),
                                    ft.Text(str(item[3]), color=cortexto),
                                ]
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text("qt", weight="bold", color=cortexto),
                                    ft.Text(str(item[6]) + "/" + str(item[5]), color=cortexto),
                                ]
                            ),
                        ]
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                expand=True,
                                controls=[
                                    ft.Text("descricao", weight="bold", color=cortexto),
                                    ft.Text(
                                        str(item[4]),
                                        no_wrap=False,
                                        color=cortexto
                                    ),
                                ]
                            ),
                        ]
                    ),
                    ft.Divider()
                ]
            )
        )

    def construir_resumo(item):
        if item[5] ==item[4]:
            corfundo = colorVariaveis['sucesso']
            cortexto = ft.Colors.BLACK
        elif item[5] < item[4]:
            corfundo = colorVariaveis['restante']
            cortexto = ft.Colors.BLACK
        elif item[5] > item[4]:
            corfundo = colorVariaveis['erro']
            cortexto = ft.Colors.WHITE
        else:
            corfundo = ft.Colors.WHITE
            cortexto = ft.Colors.BLACK
    
        def dialogo_editar(page, codprod, codfab, descricao, numbonus, qt, codetiqueta):
            print(f"dialogo_editar - Codprod: {codprod} - Codfab: {codfab} - Descricao: {descricao} - Qt: {qt} - Bônus: {numbonus} - Etiqueta: {codetiqueta}")
            campo_editar_qt = ft.TextField(
                label="Nova Quantidade",
                value=str(qt),
            )
            dialog_editar_qt = ft.AlertDialog(
                title=ft.Text("Editar Quantidade"),
                content=ft.Column(
                    controls=[
                        ft.Text(f"Produto: {descricao}", weight="bold"),
                        ft.Text(f"Codprod: {codprod}"),
                        ft.Text(f"Codfab: {codfab}"),
                        ft.Text(f"Etiqueta: {codetiqueta}"),
                        campo_editar_qt,
                    ],
                    expand=True,
                    height="100%",
                    tight=True,
                    scroll=ft.ScrollMode.AUTO
                ),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda _: page.close(dialog_editar_qt)),
                    ft.TextButton("Salvar", on_click=lambda _: (
                        print("Salvar nova quantidade", campo_editar_qt.value),
                        AtualizarQuantidade(codprod, codetiqueta, numbonus, campo_editar_qt.value, page),
                        page.close(dialog_editar_qt)
                    ))
                ]
            )
            page.open(dialog_editar_qt)
            page.update()

    # desenha apenas um bloco para um único item
        return ft.Container(
            bgcolor=corfundo,
            padding=10,
            expand=True,
            content=ft.Column(
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text("codprod", weight="bold", color=cortexto),
                                    ft.Text(str(item[0]), color=cortexto),
                                ]
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text("codfab", weight="bold", color=cortexto),
                                    ft.Text(str(item[1]), color=cortexto),
                                ]
                            ),
                        ]
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                expand=True,
                                controls=[
                                    ft.Text("descrição", weight="bold", color=cortexto),
                                    ft.Text(
                                        item[2],
                                        no_wrap=False,
                                        color=cortexto
                                    ),
                                ]
                            ),
                        ]
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text("Etiqueta", weight="bold", color=cortexto),
                                    ft.Text(str(item[6]), color=cortexto),
                                ]
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text("Qt", weight="bold", color=cortexto),
                                    ft.Text(str(item[3]), color=cortexto),
                                ]
                            ),
                            ft.Column(
                                controls=[
                                    ft.IconButton(
                                        icon=ft.Icons.EDIT,
                                        padding=10,
                                        icon_color=cortexto,
                                        on_click=lambda ev: dialogo_editar(page, item[0], item[1], item[2], numbonus, item[3], item[6])
                                    )
                                ]
                            ),
                        ]
                    ),
                    ft.Divider()
                ],
            )
        )

    def ValidarEtiqueta(codetiqueta, page):
        if not codetiqueta:
            snackbar("Etiqueta inválida!", colorVariaveis['erro'], page)
            return

        try:
            response = requests.post(
                f"{get_base_url()}/conferir_bonus",
                json={
                    "codetiqueta": codetiqueta,
                    "action": "validar_etiqueta",
                },
            )
            if response.status_code == 200:
                resposta = response.json()
                dialogo_codbarra(page, codetiqueta)
            else:
                resposta = response.json()
                mensagem = resposta.get("message")
                print(mensagem)
                snackbar(mensagem, colorVariaveis['erro'], page)
        except Exception as exc:
            print("Erro na requisição (validarEtiqueta):", exc)

    def ValidarCodbarra(codbarra, codetiqueta, page):
        if not codbarra:
            snackbar("Código de Barras inválido!", colorVariaveis['erro'], page)
            return
        
        try:
            response = requests.post(
                f"{get_base_url()}/conferir_bonus",
                json={
                    "codbarra": codbarra,
                    "action": "validar_codbarra",
                }
            )
            if response.status_code == 200:
                resposta = response.json()
                dados_codbarra = resposta.get("dados_codbarra") or []
                if not dados_codbarra:
                    snackbar("Produto não encontrado para este código de barras.", colorVariaveis['erro'], page)
                    return
                codprod = str(dados_codbarra[0][0])
                if not codigos_bonus:
                    buscar_dados_bonus(numbonus)
                produto_no_bonus = codprod in codigos_bonus
                if not produto_no_bonus:
                    snackbar("Produto não pertence a este bônus.", colorVariaveis['erro'], page)
                print(dados_codbarra)
                dialogo_produto(page, codetiqueta, dados_codbarra, produto_no_bonus)
            else:
                resposta = response.json()
                mensagem = resposta.get("message")
                print(mensagem)
                snackbar(mensagem, colorVariaveis['erro'], page)
        except Exception as exc:
            print("Erro na requisição (validarCodbarra):", exc)

    def ValidarQuantidade(codprod, codetiqueta, numbonus, codbarra,  qt, page):
        if not qt:
            snackbar("Quantidade inválida!", colorVariaveis['erro'], page)
            return

        try:
            response = requests.post(
                f"{get_base_url()}/conferir_bonus",
                json={
                    "codprod": codprod,
                    "qt": qt,
                    "numbonus": numbonus,
                    "codetiqueta": codetiqueta,
                    "codbarra": codbarra,
                    "action": "validar_quantidade",
                }
            )
            if response.status_code == 200:
                resposta = response.json()
                atualizar_tabs()
                # guardar_produto(page, codetiqueta, qt)
            else:
                resposta = response.json()
                mensagem = resposta.get("message")
                print(mensagem)
                snackbar(mensagem, colorVariaveis['erro'], page)
        except Exception as exc:
            print("Erro na requisição (validarQuantidade):", exc)

    def AtualizarQuantidade(codprod, codetiqueta, numbonus, qt, page):
        if not qt:
            snackbar("Quantidade inválida!", colorVariaveis['erro'], page)
            return

        try:
            response = requests.post(
                f"{get_base_url()}/conferir_bonus",
                json={
                    "codprod": codprod,
                    "qt": qt,
                    "numbonus": numbonus,
                    "codetiqueta": codetiqueta,
                    "action": "editar_quantidade",
                }
            )
            if response.status_code == 200:
                resposta = response.json()
                atualizar_tabs()
                # guardar_produto(page, codetiqueta, qt)
            else:
                resposta = response.json()
                mensagem = resposta.get("message")
                print(mensagem)
                snackbar(mensagem, colorVariaveis['erro'], page)
        except Exception as exc:
            print("Erro na requisição (editarQuantidade):", exc)

    def dialogo_codbarra(page, codetiqueta):
        campo_codbarra = ft.TextField(
            label="Código de Barras"
        )

        dialog_codbarra = ft.AlertDialog(
            title=ft.Text("Inserir Código de Barras"),
            content=campo_codbarra,
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda _: page.close(dialog_codbarra),
                ),
                ft.TextButton(
                    "Confirmar",
                    on_click=lambda _: ValidarCodbarra(campo_codbarra.value, codetiqueta, page),
                ),
            ]
        )
        page.open(dialog_codbarra)
        page.update()

    def dialogo_produto(page, codetiqueta, dados_codbarra, produto_no_bonus):
        campo_qt = ft.TextField(
            label="Quantidade"
        )
        status_text = "Produto pertence a este bônus." if produto_no_bonus else "Produto não pertence a este bônus."
        status_color = colorVariaveis['sucesso'] if produto_no_bonus else colorVariaveis['erro']

        def confirmar_produto(_):
            if not produto_no_bonus:
                return
            ValidarQuantidade(
                dados_codbarra[0][0],
                codetiqueta,
                numbonus,
                dados_codbarra[0][3],
                campo_qt.value,
                page
            )
            page.close(dialog_produto)
            setattr(inputEtiqueta, "value", "")
            page.update()

        dialog_produto = ft.AlertDialog(
            title=ft.Text("Inserir Produto"),
            content=ft.Column(
                controls=[
                    ft.Text(f"Etiqueta: {codetiqueta}", weight="bold"),
                    ft.Text(f"NUmbonus: {numbonus}", weight="bold"),
                    ft.Text(f"Codprod: {dados_codbarra[0][0]}"),
                    ft.Text(f"Codfab: {dados_codbarra[0][2]}"),
                    ft.Text(f"Descrição: {dados_codbarra[0][1]}"),
                    ft.Text(status_text, weight="bold", color=status_color),
                    campo_qt,
                ],
                tight=True,
                scroll=ft.ScrollMode.AUTO
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda _: page.close(dialog_produto),
                ),
                ft.TextButton(
                    "Confirmar",
                    disabled=not produto_no_bonus,
                    on_click=confirmar_produto,
                ),
            ]
        )
        page.open(dialog_produto)
        page.update()

    def finalizar(page, numbonus):
        try:
            response = requests.post(
                f"{get_base_url()}/conferir_bonus",
                json={
                    "numbonus": numbonus,
                    "matricula": matricula,
                    "action": "finalizar",
                }
            )
            if response.status_code == 200:
                resposta = response.json()
                navigate_to("/buscar_bonus")
                snackbar(resposta.get("message"), colorVariaveis['sucesso'], page)
            else:
                resposta = response.json()
                mensagem = resposta.get("message")
                print(mensagem)
                snackbar(mensagem, colorVariaveis['erro'], page)
        except Exception as exc:
            print("Erro na requisição (finalizar):", exc)

    atualizar_tabs()

    titulo = ft.Text(
        "Conferir Bonus",
        size=24, weight="bold",
        color=colorVariaveis['titulo']
    )
    cabecalho = ft.Row(
        controls=[
            ft.Text(
                f"Número do bonus: {numbonus}",
                size=16, weight="bold"
            )
        ]
    )
    inputEtiqueta = ft.TextField(
        label="Etiqueta",
        border_radius=ft.border_radius.all(10),
        border_color=colorVariaveis['bordarInput'],
    )
    btnValidarEtiqueta = ft.ElevatedButton(
        text="Validar Etiqueta",
        on_click=lambda e: ValidarEtiqueta(inputEtiqueta.value, page)
    )

    tabConferir = ft.Container(
        padding=10,
        content=ft.Column(
            controls=[
                inputEtiqueta,
                btnValidarEtiqueta,
            ]
        )
    )

    tabFinalizar = ft.Container(
        padding=10,
        content=ft.Column(
            controls=[
                ft.ElevatedButton(
                    text="Finalizar",
                    bgcolor=colorVariaveis['botaoAcao'],
                    on_click=lambda e: finalizar(page, numbonus)
                )
            ]
        )
    )

    tabs = ft.Tabs(
        expand=True,
        width="100%",
        height="100%",
        selected_index=0,
        tabs=[
            ft.Tab(text="Conferir", content=tabConferir),
            ft.Tab(text="Itens", content=tab_itens_container,),
            ft.Tab(text="Resumo", content=tab_resumo_container,),
            ft.Tab(text="Finalizar", content=tabFinalizar),
        ]
    )


    return ft.View(
        route="/conferir_bonus",
        controls=[
            header,
            titulo,
            cabecalho,
            tabs
        ],
    )