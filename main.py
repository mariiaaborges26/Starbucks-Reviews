import os
import re
import flet as ft
import hashlib
from supabase import create_client, Client
import json
import urllib.request
import urllib.parse

SUPABASE_URL = "https://bnnprbudzqtkbaagoasw.supabase.co"
SUPABASE_KEY = "sb_publishable_h4ztQ1CapJXv_35DP3xcBw_TQ3T347Z"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
ADMIN_USER = os.environ.get("ADMIN_USER", "mariiaaborges").lower()

def _http_json(req, timeout=10):
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8"))


def traduzir_texto(texto, origem, destino):
    """Devolve a traducao ou None se falhar."""
    if not texto or origem == destino:
        return texto

    chave_deepl = os.environ.get("DEEPL_KEY")
    if chave_deepl:
        try:
            corpo = json.dumps({
                "text": [texto],
                "source_lang": origem.upper(),
                "target_lang": "EN-GB" if destino == "en" else "PT-PT",
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api-free.deepl.com/v2/translate",
                data=corpo,
                headers={
                    "Authorization": f"DeepL-Auth-Key {chave_deepl}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            trad = _http_json(req)["translations"][0]["text"]
            if trad.strip():
                return trad
        except Exception as ex:
            print("ERRO DEEPL:", repr(ex), flush=True)

    q = urllib.parse.quote(texto)
    try:
        url = f"https://api.mymemory.translated.net/get?q={q}&langpair={origem}|{destino}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        trad = _http_json(req).get("responseData", {}).get("translatedText", "")
        if trad.strip():
            return trad
    except Exception as ex:
        print("ERRO MYMEMORY:", repr(ex), flush=True)

    try:
        url = ("https://translate.googleapis.com/translate_a/single"
               f"?client=gtx&sl={origem}&tl={destino}&dt=t&q={q}")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        dados = _http_json(req)
        trad = "".join(b[0] for b in dados[0] if b and b[0])
        if trad.strip():
            return trad
    except Exception as ex:
        print("ERRO GOOGLE:", repr(ex), flush=True)

    return None


TEXTOS = {
    "pt": {
        "user": "Nome de utilizador",
        "pin": "PIN ou Palavra-passe",
        "rec": "Palavra de recuperação (ex: nome do animal)",
        "entrar": "Entrar",
        "criar_conta": "Criar Nova Conta",
        "esqueci": "Esqueci-me da palavra-passe / PIN",
        "err_vazio": "Preencha o nome e a palavra-passe.",
        "verificando": "A verificar...",
        "err_nao_enc": "Utilizador não encontrado. Clique em 'Criar Nova Conta'.",
        "err_pin_inc": "Palavra-passe incorreta!",
        "aviso_rec": "Preencha também a palavra de recuperação e clique novamente em 'Criar Nova Conta'.",
        "err_pass_fraca": "A palavra-passe deve ter mín. 6 caracteres, letras, números e 1 símbolo (ex: !@#$).",
        "err_campos": "Preencha todos os campos corretamente.",
        "rec_titulo": "🔑 Recuperar Acesso",
        "rec_novo_pin": "Nova Palavra-passe",
        "guardar_pin": "Guardar Nova Palavra-passe",
        "voltar_login": "Voltar ao Login",
        "pin_alterado": "Palavra-passe alterada! Já pode entrar.",
        "ola": "Olá",
        "sair": "Sair",
        "escolha_prod": "Escolha o produto",
        "add_menu_titulo": "➕ Adicionar Produto ao Menu Global",
        "novo_prod_nome": "Nome da nova bebida/comida",
        "categoria": "Categoria",
        "epoca": "Época",
        "guardar_menu": "Guardar no Menu",
        "fechar": "Fechar",
        "nota": "Nota",
        "opiniao": "A sua opinião",
        "publicar": "Publicar Review",
        "guardar_alt": "Guardar Alterações",
        "cancelar": "Cancelar",
        "pesquisar": "🔍 Pesquisar bebida, comida ou autor...",
        "todas": "Todas",
        "sem_coment": "Sem comentário.",
        "por": "por",
        "err_prod_existe": "Esse produto já existe na lista!",
        "err_esc_prod": "Escolha um produto",
        "Bebida Quente": "Bebida Quente",
        "Bebida Fria": "Bebida Fria",
        "Comida / Pastelaria": "Comida / Pastelaria",
        "Anual": "Anual",
        "Sazonal": "Sazonal",
        "filtros": "Filtros",
        "err_nome_existe": "Já existe alguém com esse nome de utilizador!",
        "confirmar_apagar": "Clique outra vez para apagar"
    },
    "en": {
        "user": "Username",
        "pin": "PIN or Password",
        "rec": "Recovery word (e.g., pet's name)",
        "entrar": "Log In",
        "criar_conta": "Create New Account",
        "esqueci": "Forgot password / PIN",
        "err_vazio": "Please enter your username and password.",
        "verificando": "Checking...",
        "err_nao_enc": "User not found. Click 'Create New Account'.",
        "err_pin_inc": "Incorrect password!",
        "aviso_rec": "Also fill in the recovery word and click 'Create New Account' again.",
        "err_pass_fraca": "Password needs min. 6 chars, letters, numbers & 1 symbol (e.g., !@#$).",
        "err_campos": "Please fill in all fields correctly.",
        "rec_titulo": "🔑 Recover Access",
        "rec_novo_pin": "New Password",
        "guardar_pin": "Save New Password",
        "voltar_login": "Back to Login",
        "pin_alterado": "Password updated! You can log in now.",
        "ola": "Hello",
        "sair": "Log Out",
        "escolha_prod": "Choose item",
        "add_menu_titulo": "➕ Add Item to Global Menu",
        "novo_prod_nome": "New drink/food name",
        "categoria": "Category",
        "epoca": "Season",
        "guardar_menu": "Save to Menu",
        "fechar": "Close",
        "nota": "Rating",
        "opiniao": "Your review",
        "publicar": "Post Review",
        "guardar_alt": "Save Changes",
        "cancelar": "Cancel",
        "pesquisar": "🔍 Search drink, food, or author...",
        "todas": "All",
        "sem_coment": "No comment.",
        "por": "by",
        "err_prod_existe": "This item is already on the list!",
        "err_esc_prod": "Choose an item",
        "Bebida Quente": "Hot Drink",
        "Bebida Fria": "Cold Drink",
        "Comida / Pastelaria": "Food / Pastry",
        "Anual": "Year-round",
        "Sazonal": "Seasonal",
        "filtros": "Filters",
        "err_nome_existe": "Someone already has that username!",
        "confirmar_apagar": "Click again to delete"
    }
}

def encriptar_texto(texto):
    return hashlib.sha256(texto.strip().lower().encode()).hexdigest()

def password_segura(pw):
    if len(pw) < 6:
        return False
    tem_letra = bool(re.search(r"[a-zA-Z]", pw))
    tem_numero = bool(re.search(r"\d", pw))
    tem_especial = bool(re.search(r"[^a-zA-Z0-9\s]", pw))
    return tem_letra and tem_numero and tem_especial

def main(page: ft.Page):
    page.title = "Sip & Score"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 450
    page.window_height = 800
    page.padding = 20

    sessao = {"utilizador": None, "idioma": "pt"}
    id_edicao = [None]
    catalogo_produtos = []

    def t(chave):
        return TEXTOS[sessao["idioma"]].get(chave, chave)
        
    def e_admin():
        return (sessao["utilizador"] or "").lower() == ADMIN_USER

    def mudar_idioma(e):
        sessao["idioma"] = "en" if sessao["idioma"] == "pt" else "pt"
        if sessao["utilizador"]:
            mostrar_ecra_principal()
        else:
            mostrar_ecra_login()

    def botao_idioma():
        label = "🇬🇧 EN" if sessao["idioma"] == "pt" else "🇵🇹 PT"
        return ft.OutlinedButton(label, on_click=mudar_idioma, height=34)

    # --- ECRÃ 1: LOGIN ---
    campo_user = ft.TextField(border_radius=10)
    campo_pin = ft.TextField(password=True, can_reveal_password=True, border_radius=10, on_submit=lambda e: fazer_login(e))
    campo_seguranca = ft.TextField(border_radius=10, visible=False)
    mensagem_erro = ft.Text(color=ft.Colors.RED_600, size=14)

    def fazer_login(e):
        mensagem_erro.color = ft.Colors.RED_600
        nome = " ".join(campo_user.value.split())
        pin = campo_pin.value.strip()
        if not nome or not pin:
            mensagem_erro.value = t("err_vazio"); page.update(); return
        mensagem_erro.value = t("verificando"); page.update()
        res = supabase.table("utilizadores").select("*").eq("nome_chave", nome.lower()).execute()
        utilizador_db = next(iter(res.data), None)
        if not utilizador_db:
            mensagem_erro.value = t("err_nao_enc"); page.update(); return
        if utilizador_db["pin"] != encriptar_texto(pin):
            mensagem_erro.value = t("err_pin_inc"); page.update(); return
        sessao["utilizador"] = utilizador_db["nome_original"]
        campo_pin.value, mensagem_erro.value = "", ""
        mostrar_ecra_principal()

    def nome_existe(nome):
        res = supabase.table("utilizadores").select("id").eq("nome_chave", nome.lower()).execute()
        return bool(res.data)

    def criar_conta(e):
        nome = " ".join(campo_user.value.split())
        mensagem_erro.color = ft.Colors.RED_600

        if not nome:
            mensagem_erro.value = t("err_vazio"); page.update(); return
        if nome_existe(nome):
            campo_seguranca.visible = False
            mensagem_erro.value = t("err_nome_existe")
            campo_user.focus(); page.update(); return

        if not campo_seguranca.visible:
            campo_seguranca.visible = True
            mensagem_erro.color = "#00704A"
            mensagem_erro.value = t("aviso_rec")
            page.update(); return

        pin = campo_pin.value.strip()
        seguranca = campo_seguranca.value.strip()

        if not seguranca:
            mensagem_erro.value = t("err_campos"); page.update(); return
        if not password_segura(pin):
            mensagem_erro.value = t("err_pass_fraca"); page.update(); return

        supabase.table("utilizadores").insert({
            "nome_chave": nome.lower(), "nome_original": nome,
            "pin": encriptar_texto(pin), "palavra_seguranca": encriptar_texto(seguranca)
        }).execute()

        sessao["utilizador"] = nome
        campo_pin.value, campo_seguranca.value, mensagem_erro.value = "", "", ""
        campo_seguranca.visible = False
        mostrar_ecra_principal()

    def mostrar_ecra_recuperar(e=None):
        rec_user = ft.TextField(label=t("user"), value=campo_user.value, border_radius=10)
        rec_seg = ft.TextField(label=t("rec"), border_radius=10)
        rec_pin = ft.TextField(label=t("rec_novo_pin"), password=True, can_reveal_password=True, border_radius=10)
        rec_msg = ft.Text(color=ft.Colors.RED_600, size=14)

        def redefinir(ev):
            nome, seg, npin = " ".join(rec_user.value.split()), rec_seg.value.strip(), rec_pin.value.strip()
            if not nome or not seg:
                rec_msg.value = t("err_campos"); page.update(); return
            if not password_segura(npin):
                rec_msg.value = t("err_pass_fraca"); page.update(); return
            res = supabase.table("utilizadores").select("*").eq("nome_chave", nome.lower()).execute()
            utilizador_db = next(iter(res.data), None)
            if not utilizador_db or utilizador_db["palavra_seguranca"] != encriptar_texto(seg):
                rec_msg.value = t("err_pin_inc"); page.update(); return
            supabase.table("utilizadores").update({"pin": encriptar_texto(npin)}).eq("nome_chave", nome.lower()).execute()
            mensagem_erro.color = "#00704A"; mensagem_erro.value = t("pin_alterado")
            mostrar_ecra_login()

        page.clean()
        page.add(
            ft.Row([ft.Container(expand=True), botao_idioma()]),
            ft.Text(t("rec_titulo"), size=26, weight=ft.FontWeight.BOLD, color="#00704A"),
            rec_user, rec_seg, rec_pin, rec_msg,
            ft.Button(t("guardar_pin"), bgcolor="#00704A", color=ft.Colors.WHITE, width=400, height=45, on_click=redefinir),
            ft.TextButton(t("voltar_login"), on_click=lambda ev: mostrar_ecra_login())
        )
        page.update()

        def mostrar_ecra_login():
        campo_user.label = t("user")
        campo_pin.label = t("pin")
        campo_seguranca.label = t("rec")

        if mensagem_erro.value in ["Palavra-passe incorreta!", "Incorrect password!"]:
            mensagem_erro.value = t("err_pin_inc")
        elif mensagem_erro.value in ["Preencha o nome e a palavra-passe.", "Please enter your username and password."]:
            mensagem_erro.value = t("err_vazio")
        elif mensagem_erro.value in ["Utilizador não encontrado. Clique em 'Criar Nova Conta'.", "User not found. Click 'Create New Account'."]:
            mensagem_erro.value = t("err_nao_enc")

        page.clean()

        conteudo_login = ft.Column(
            controls=[
                ft.Text(
                    "☕ Sip & Score 🍪",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color="#00704A",
                    text_align=ft.TextAlign.CENTER
                ),
                campo_user,
                campo_pin,
                campo_seguranca,
                mensagem_erro,
                ft.Button(
                    t("entrar"),
                    bgcolor="#00704A",
                    color=ft.Colors.WHITE,
                    width=400,
                    height=45,
                    on_click=fazer_login
                ),
                ft.OutlinedButton(
                    t("criar_conta"),
                    width=400,
                    height=45,
                    on_click=criar_conta
                ),
                ft.TextButton(
                    t("esqueci"),
                    on_click=mostrar_ecra_recuperar
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
            spacing=15
        )

        page.add(
            ft.Row(
                controls=[
                    ft.Container(expand=True),
                    botao_idioma()
                ]
            ),
            conteudo_login
        )

        page.update()
    # --- ECRÃ 2: CATÁLOGO E REVIEWS ---
    dropdown_produto = ft.Dropdown(border_radius=10, expand=True)
    novo_prod_nome = ft.TextField(border_radius=10)
    novo_prod_cat = ft.Dropdown(border_radius=10, expand=True, value="Bebida Fria")
    novo_prod_epoca = ft.Dropdown(border_radius=10, expand=True, value="Anual")
    msg_novo_prod = ft.Text(color=ft.Colors.RED_600, size=12)

    def carregar_catalogo(selecionar_nome=None):
        nonlocal catalogo_produtos
        res = supabase.table("produtos").select("*").order("nome").execute()
        catalogo_produtos = res.data
        dropdown_produto.options = [
            ft.dropdown.Option(p["nome"], f"{p['nome']} ({t(p['epoca'])})") for p in catalogo_produtos
        ]
        if selecionar_nome:
            dropdown_produto.value = selecionar_nome
        page.update()

    def guardar_novo_produto(e):
        nome = " ".join(novo_prod_nome.value.split()).title()
        if not nome:
            msg_novo_prod.value = t("err_esc_prod"); page.update(); return
        if any(p["nome"].lower() == nome.lower() for p in catalogo_produtos):
            msg_novo_prod.value = t("err_prod_existe"); page.update(); return
        supabase.table("produtos").insert({"nome": nome, "categoria": novo_prod_cat.value, "epoca": novo_prod_epoca.value}).execute()
        novo_prod_nome.value, msg_novo_prod.value = "", ""
        painel_novo_produto.visible = False
        carregar_catalogo(selecionar_nome=nome)

    txt_add_titulo = ft.Text(weight=ft.FontWeight.BOLD, color="#00704A")
    btn_guardar_menu = ft.Button("Guardar", bgcolor="#00704A", color=ft.Colors.WHITE, on_click=guardar_novo_produto)
    btn_fechar_menu = ft.TextButton("Fechar", on_click=lambda e: setattr(painel_novo_produto, "visible", False) or page.update())

    painel_novo_produto = ft.Container(
        visible=False, bgcolor="#E8F5E9", padding=12, border_radius=10, border=ft.Border.all(1, "#00704A"),
        content=ft.Column([
            txt_add_titulo,
            novo_prod_nome,
            ft.Row([novo_prod_cat, novo_prod_epoca]),
            msg_novo_prod,
            ft.Row([btn_guardar_menu, btn_fechar_menu])
        ], spacing=8)
    )

    nota = ft.Dropdown(border_radius=10, width=130, value="5", options=[
        ft.dropdown.Option("5", "⭐⭐⭐⭐⭐"), ft.dropdown.Option("4", "⭐⭐⭐⭐"),
        ft.dropdown.Option("3", "⭐⭐⭐"), ft.dropdown.Option("2", "⭐⭐"), ft.dropdown.Option("1", "⭐")
    ])
    comentario = ft.TextField(multiline=True, min_lines=1, max_lines=3, border_radius=10)

    barra_pesquisa = ft.TextField(border_radius=10, on_change=lambda e: atualizar_lista())
    filtro_cat = ft.Dropdown(border_radius=10, expand=True, value="Todas", on_select=lambda e: atualizar_lista())
    filtro_epoca = ft.Dropdown(border_radius=10, expand=True, value="Todas", on_select=lambda e: atualizar_lista())

    lista_visual = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)

    def iniciar_edicao(rev):
        id_edicao[0] = rev["id"]
        dropdown_produto.value, nota.value = rev["produto"], rev["nota"]
        comentario.value = "" if rev["comentario"] in ["Sem comentário.", "No comment."] else rev["comentario"]
        botao_publicar.content = ft.Text(t("guardar_alt"))
        botao_publicar.bgcolor = "#D97706"
        botao_cancelar.visible = True
        page.update()

    def cancelar_edicao(e=None):
        id_edicao[0] = None
        dropdown_produto.value, comentario.value = None, ""
        botao_publicar.content = ft.Text(t("publicar"))
        botao_publicar.bgcolor = "#00704A"
        botao_cancelar.visible = False
        page.update()

    def apagar_review(rid):
        if id_edicao[0] == rid: cancelar_edicao()
        supabase.table("reviews").delete().eq("id", rid).execute()
        atualizar_lista()

    def atualizar_lista(e=None):
        lista_visual.controls.clear()
        nome_logado = sessao["utilizador"].lower()
        termo = barra_pesquisa.value.strip().lower()
        mapa_produtos = {p["nome"]: p for p in catalogo_produtos}

        res = supabase.table("reviews").select("*").order("id", desc=True).execute()
        for r in res.data:
            info_prod = mapa_produtos.get(r["produto"], {"categoria": r["categoria"], "epoca": "Anual"})
            if termo and termo not in r["produto"].lower() and termo not in r["utilizador"].lower() and termo not in r["comentario"].lower():
                continue
            if filtro_cat.value != "Todas" and info_prod["categoria"] != filtro_cat.value:
                continue
            if filtro_epoca.value != "Todas" and info_prod["epoca"] != filtro_epoca.value:
                continue

            if r["comentario"] in ["Sem comentário.", "No comment."]:
                texto_coment = t("sem_coment")
            else:
                texto_coment = r.get("comentario_" + sessao["idioma"]) or r["comentario"]

            acoes = ft.Row(spacing=0)
            if r["utilizador"].lower() == nome_logado:
                acoes.controls = [
                    ft.IconButton(icon=ft.Icons.EDIT, icon_color="#00704A", on_click=lambda e, rev=r: iniciar_edicao(rev)),
                    ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED_600, on_click=lambda e, rid=r["id"]: apagar_review(rid))
                ]
            elif e_admin():
                acoes.controls = [
                    ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED_600, on_click=lambda e, rid=r["id"]: apagar_review(rid))
                ]
            lista_visual.controls.append(ft.Container(
                bgcolor="#F1F8F5", border=ft.Border.all(1, "#00704A"), border_radius=12, padding=12,
                content=ft.Column([
                    ft.Row([ft.Text(r["produto"], weight=ft.FontWeight.BOLD, size=15, color="#00704A", expand=True), ft.Text("⭐" * int(r["nota"])), acoes]),
                    ft.Text(f"{t(info_prod['categoria'])} ({t(info_prod['epoca'])}) • {t('por')} {r['utilizador']}", size=12, color=ft.Colors.GREY_700),
                    ft.Text(texto_coment, size=14)
                ], spacing=4)
            ))
        page.update()


    def guardar_review(e):
        if not dropdown_produto.value:
            dropdown_produto.error_text = t("err_esc_prod"); page.update(); return
        dropdown_produto.error_text = None
        info_prod = next((p for p in catalogo_produtos if p["nome"] == dropdown_produto.value), {"categoria": "Bebida Fria"})

        texto = comentario.value.strip()
        idioma = sessao["idioma"]
        outro = "en" if idioma == "pt" else "pt"
        trad = traduzir_texto(texto, idioma, outro) if texto else None
        dados = {
            "utilizador": sessao["utilizador"],
            "produto": dropdown_produto.value,
            "categoria": info_prod["categoria"],
            "nota": nota.value,
            "comentario": texto or "Sem comentário.",
            "comentario_pt": (texto if idioma == "pt" else trad) if texto else None,
            "comentario_en": (texto if idioma == "en" else trad) if texto else None,
        }

        if id_edicao[0] is not None:
            supabase.table("reviews").update(dados).eq("id", id_edicao[0]).execute(); cancelar_edicao()
        else:
            supabase.table("reviews").insert(dados).execute(); dropdown_produto.value, comentario.value = None, ""
        atualizar_lista()

    def sair(e):
        cancelar_edicao(); sessao["utilizador"] = None; campo_user.value, campo_pin.value, campo_seguranca.value, mensagem_erro.value = "", "", "", ""; campo_seguranca.visible = False; mostrar_ecra_login()

    botao_publicar = ft.Button("Publicar", bgcolor="#00704A", color=ft.Colors.WHITE, expand=True, height=42, on_click=guardar_review)
    botao_cancelar = ft.Button("Cancelar", bgcolor=ft.Colors.GREY_400, color=ft.Colors.BLACK, height=42, visible=False, on_click=cancelar_edicao)
    msg_admin = ft.Text(size=12, color=ft.Colors.RED_600)
    pendente_apagar = [None]

    def apagar_produto(e):
        nome = dropdown_produto.value
        if not nome:
            msg_admin.value = t("err_esc_prod"); page.update(); return
        if pendente_apagar[0] != nome:
            pendente_apagar[0] = nome
            msg_admin.value = f"{t('confirmar_apagar')} '{nome}'"
            page.update(); return
        supabase.table("reviews").delete().eq("produto", nome).execute()
        supabase.table("produtos").delete().eq("nome", nome).execute()
        pendente_apagar[0] = None
        msg_admin.value = ""
        dropdown_produto.value = None
        carregar_catalogo()
        atualizar_lista()
        
    def mostrar_ecra_principal():
        dropdown_produto.label = t("escolha_prod")
        txt_add_titulo.value = t("add_menu_titulo")
        novo_prod_nome.label = t("novo_prod_nome")
        novo_prod_cat.label = t("categoria")
        novo_prod_cat.options = [
            ft.dropdown.Option("Bebida Quente", t("Bebida Quente")),
            ft.dropdown.Option("Bebida Fria", t("Bebida Fria")),
            ft.dropdown.Option("Comida / Pastelaria", t("Comida / Pastelaria"))
        ]
        novo_prod_epoca.label = t("epoca")
        novo_prod_epoca.options = [
            ft.dropdown.Option("Anual", t("Anual")),
            ft.dropdown.Option("Sazonal", t("Sazonal"))
        ]
        btn_guardar_menu.content = ft.Text(t("guardar_menu"))
        btn_fechar_menu.content = ft.Text(t("fechar"))
        nota.label = t("nota")
        comentario.label = t("opiniao")
        botao_publicar.content = ft.Text(t("guardar_alt") if id_edicao[0] else t("publicar"))
        botao_cancelar.content = ft.Text(t("cancelar"))
        barra_pesquisa.label = t("pesquisar")

        filtro_cat.label = t("categoria")
        filtro_cat.options = [
            ft.dropdown.Option("Todas", t("todas")),
            ft.dropdown.Option("Bebida Quente", t("Bebida Quente")),
            ft.dropdown.Option("Bebida Fria", t("Bebida Fria")),
            ft.dropdown.Option("Comida / Pastelaria", t("Comida / Pastelaria"))
        ]
        filtro_epoca.label = t("epoca")
        filtro_epoca.options = [
            ft.dropdown.Option("Todas", t("todas")),
            ft.dropdown.Option("Anual", t("Anual")),
            ft.dropdown.Option("Sazonal", t("Sazonal"))
        ]
        painel_filtros = ft.Column([
            barra_pesquisa,
            ft.Row([filtro_cat, filtro_epoca])
        ], visible=False, spacing=8)

        page.clean()
        carregar_catalogo()
        botoes_produto = [
            dropdown_produto,
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE, icon_color="#00704A", icon_size=32,
                on_click=lambda e: setattr(painel_novo_produto, "visible", True) or page.update()
            ),
        ]
        if e_admin():
            botoes_produto.append(
                ft.IconButton(
                    icon=ft.Icons.DELETE, icon_color=ft.Colors.RED_600, icon_size=28,
                    tooltip="Admin", on_click=apagar_produto
                )
            )

        page.add(
            ft.Row([
                ft.Text(f"☕ {t('ola')}, {sessao['utilizador']}!", size=18, weight=ft.FontWeight.BOLD, color="#00704A", expand=True),
                botao_idioma(),
                ft.IconButton(icon=ft.Icons.REFRESH, on_click=lambda e: (carregar_catalogo(), atualizar_lista())),
                ft.TextButton(t("sair"), icon=ft.Icons.LOGOUT, on_click=sair)
            ]),
            ft.Row(botoes_produto),
            msg_admin,
            painel_novo_produto,
            ft.Row([nota, ft.Container(comentario, expand=True)]),
            ft.Row([botao_publicar, botao_cancelar]),
            ft.Divider(height=15, color="#00704A"),
            ft.Row([
                ft.OutlinedButton(
                    t("filtros"),
                    icon=ft.Icons.FILTER_LIST,
                    on_click=lambda e: setattr(painel_filtros, "visible", not painel_filtros.visible) or page.update()
                )
            ]),
            painel_filtros,
            lista_visual
        )
        atualizar_lista()
        atualizar_lista()

    mostrar_ecra_login()

ft.run(
    main,
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8000)),
    assets_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
)
