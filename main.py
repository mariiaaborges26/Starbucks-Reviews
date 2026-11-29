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

COR = "#4E5F4B"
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
        "criar_conta": "Criar Conta",
        "esqueci": "Esqueci-me da palavra-passe / PIN",
        "err_vazio": "Preencha o nome e a palavra-passe.",
        "verificando": "A verificar...",
        "err_nao_enc": "Utilizador não encontrado. Clique em 'Não tem conta? Crie uma!'.",
        "err_pin_inc": "Palavra-passe incorreta!",
        "err_pass_fraca": "A palavra-passe deve ter mín. 6 caracteres, letras, números e 1 símbolo (ex: !@#$).",
        "err_campos": "Preencha todos os campos corretamente.",
        "err_nome_existe": "Já existe alguém com esse nome de utilizador!",
        "rec_titulo": "🔑 Recuperar Acesso",
        "rec_novo_pin": "Nova Palavra-passe",
        "guardar_pin": "Guardar Nova Palavra-passe",
        "voltar_login": "Voltar ao Login",
        "pin_alterado": "Palavra-passe alterada! Já pode entrar.",
        "subtitulo": "Avalie & Comente sobre as suas bebidas favoritas",
        "bem_vindo": "Bem-Vinda de volta!\nEntra na tua conta para continuares",
        "sem_conta": "Não tem conta? Crie uma!",
        "registo_titulo": "Criar conta",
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
        "confirmar_apagar": "Clique outra vez para apagar",
        "apagar_conta": "Eliminar conta",
        "apagar_conta_titulo": "Eliminar a sua conta?",
        "apagar_conta_aviso": "A conta será eliminada de forma permanente. Os seus comentários ficam na app, mas deixam de ter o seu nome.",
        "apagar_conta_confirmar": "Eliminar",
        "conta_eliminada": "Conta eliminada",
        "Bebida Quente": "Bebida Quente",
        "Bebida Fria": "Bebida Fria",
        "Comida / Pastelaria": "Comida / Pastelaria",
        "Anual": "Anual",
        "Sazonal": "Sazonal",
        "filtros": "Filtros",
        "avaliar": "Avalie o produto",
        "tutorial": "Ver tutorial",
        "tutorial_titulo": "🧭 Guia rápido",
        "tutorial_intro": "Estes são os botões principais da app:",
        "tutorial_ok": "Entendi!",
        "tutorial_settings": "A roda dentada abre as definições: mudar idioma, ver tutorial, sair ou eliminar a conta.",
        "tutorial_refresh": "Atualiza o catálogo de produtos e a lista de reviews.",
        "tutorial_avaliar": "Abre o painel para escolher um produto, dar nota e escrever uma review.",
        "tutorial_filtros": "Mostra a pesquisa e os filtros por categoria e época.",
        "tutorial_add": "Adiciona um novo produto ao menu global.",
        "tutorial_delete": "Só para admin: apaga o produto selecionado e as reviews associadas.",
        "tutorial_rever": "Podes voltar a ver este guia: roda dentada > Ver tutorial."
    },
    "en": {
        "user": "Username",
        "pin": "PIN or Password",
        "rec": "Recovery word (e.g., pet's name)",
        "entrar": "Log In",
        "criar_conta": "Create Account",
        "esqueci": "Forgot password / PIN",
        "err_vazio": "Please enter your username and password.",
        "verificando": "Checking...",
        "err_nao_enc": "User not found. Click 'Don't have an account? Create one!'.",
        "err_pin_inc": "Incorrect password!",
        "err_pass_fraca": "Password needs min. 6 chars, letters, numbers & 1 symbol (e.g., !@#$).",
        "err_campos": "Please fill in all fields correctly.",
        "err_nome_existe": "Someone already has that username!",
        "rec_titulo": "🔑 Recover Access",
        "rec_novo_pin": "New Password",
        "guardar_pin": "Save New Password",
        "voltar_login": "Back to Login",
        "pin_alterado": "Password updated! You can log in now.",
        "subtitulo": "Rate & Review your favorite drinks",
        "bem_vindo": "Welcome back!\nLog in to your account to continue",
        "sem_conta": "Don't have an account? Create one!",
        "registo_titulo": "Create account",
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
        "confirmar_apagar": "Click again to delete",
        "apagar_conta": "Delete account",
        "apagar_conta_titulo": "Delete your account?",
        "apagar_conta_aviso": "Your account will be permanently deleted. Your reviews stay in the app, but will no longer show your name.",
        "apagar_conta_confirmar": "Delete",
        "conta_eliminada": "Deleted account",
        "Bebida Quente": "Hot Drink",
        "Bebida Fria": "Cold Drink",
        "Comida / Pastelaria": "Food / Pastry",
        "Anual": "Year-round",
        "Sazonal": "Seasonal",
        "filtros": "Filters",
        "avaliar": "Review an item",
        "tutorial": "View tutorial",
        "tutorial_titulo": "🧭 Quick guide",
        "tutorial_intro": "These are the main buttons in the app:",
        "tutorial_ok": "Got it!",
        "tutorial_settings": "The gear opens settings: change language, view tutorial, log out or delete your account.",
        "tutorial_refresh": "Refreshes the product catalogue and the review list.",
        "tutorial_avaliar": "Opens the panel to choose a product, rate it and write a review.",
        "tutorial_filtros": "Shows search and filters by category and season.",
        "tutorial_add": "Adds a new product to the global menu.",
        "tutorial_delete": "Admin only: deletes the selected product and its reviews.",
        "tutorial_rever": "You can reopen this guide: gear > View tutorial."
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


def com_fundo(*controlos, scroll=True, centrado=False, page_ref=None):
    cartao = ft.Container(
        padding=24, border_radius=24,
        bgcolor=ft.Colors.with_opacity(0.985, "#FFF5EA"),
        content=ft.Column(
            list(controlos), spacing=12, expand=not centrado,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            scroll=ft.ScrollMode.AUTO if scroll else None,
        ),
        col={"xs": 12, "md": 8, "lg": 5},
        expand=not centrado,
        margin=0 if centrado else 12,
    )
    if centrado:
        corpo = ft.Container(
            expand=True, padding=12,
            content=ft.Column(
                [ft.ResponsiveRow([cartao], alignment=ft.MainAxisAlignment.CENTER)],
                alignment=ft.MainAxisAlignment.CENTER, scroll=ft.ScrollMode.AUTO, expand=True,
            ),
        )
    else:
        largura = min((page_ref.width or 700) - 24, 700)   # largura máxima do cartão
        cartao.expand = False
        cartao.width = largura
        cartao.height = (page_ref.height or 800) - 8
        margin=ft.Margin.symmetric(vertical=24)
        corpo = ft.Row([cartao], alignment=ft.MainAxisAlignment.CENTER, vertical_alignment=ft.CrossAxisAlignment.STRETCH)
    return ft.Stack(
        [
            ft.Image(
                src="fundo.jpg", fit=ft.BoxFit.COVER,
                left=0, top=0, right=0, bottom=0,
            ),
            ft.Container(corpo, left=0, top=0, right=0, bottom=0),
        ],
        expand=True,
    )


def campo(icone, **kw):
    return ft.TextField(
        border_radius=30, filled=True, prefix_icon=icone,
        bgcolor=ft.Colors.with_opacity(0.7, ft.Colors.WHITE),
        border_color="#D9C7B8", **kw
    )


def estilo_cheio():
    return ft.ButtonStyle(bgcolor=COR, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=30))


def estilo_contorno():
    return ft.ButtonStyle(color=COR, shape=ft.RoundedRectangleBorder(radius=30))


async def main(page: ft.Page):
    prefs = ft.SharedPreferences()
    page.title = "Sip & Score"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 450
    page.window_height = 800
    page.padding = 0
    page.fonts = {
        "Quicksand": "https://raw.githubusercontent.com/google/fonts/main/ofl/quicksand/Quicksand%5Bwght%5D.ttf",
    }
    page.theme = ft.Theme(font_family="Quicksand")

    sessao = {"utilizador": None, "idioma": "pt"}
    id_edicao = [None]
    catalogo_produtos = []
    ecra_atual = [None]

    def t(chave):
        return TEXTOS[sessao["idioma"]].get(chave, chave)

    def e_admin():
        return (sessao["utilizador"] or "").lower() == ADMIN_USER

    def guardar_sessao(nome_chave):
        page.run_task(prefs.set, "sessao_user", nome_chave)

    def limpar_sessao():
        page.run_task(prefs.remove, "sessao_user")

    def centro(controlo):
        return ft.Row([controlo], alignment=ft.MainAxisAlignment.CENTER)

    def mudar_idioma(e):
        sessao["idioma"] = "en" if sessao["idioma"] == "pt" else "pt"
        if sessao["utilizador"]:
            mostrar_ecra_principal()
        elif ecra_atual[0] == "registo":
            mostrar_ecra_registo()
        elif ecra_atual[0] == "recuperar":
            mostrar_ecra_recuperar()
        else:
            mostrar_ecra_login()

    def botao_idioma():
        label = "🇬🇧 EN" if sessao["idioma"] == "pt" else "🇵🇹 PT"
        return ft.OutlinedButton(label, on_click=mudar_idioma, height=34, style=estilo_contorno())
    def fechar_tutorial(e=None):
        if sessao["utilizador"]:
            try:
                supabase.table("utilizadores").update(
                    {"tutorial_visto": True}
                ).eq("nome_chave", sessao["utilizador"].lower()).execute()
            except Exception as ex:
                print("ERRO TUTORIAL:", repr(ex), flush=True)
        page.pop_dialog()

    def mostrar_tutorial(e=None):
        passos = [
            (ft.Icons.SETTINGS, t("tutorial_settings")),
            (ft.Icons.REFRESH, t("tutorial_refresh")),
            (ft.Icons.RATE_REVIEW, t("tutorial_avaliar")),
            (ft.Icons.FILTER_LIST, t("tutorial_filtros")),
            (ft.Icons.ADD_CIRCLE, t("tutorial_add")),
        ]
        if e_admin():
            passos.append((ft.Icons.DELETE, t("tutorial_delete")))
        passos.append((ft.Icons.HELP_OUTLINE, t("tutorial_rever")))
        page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text(t("tutorial_titulo")),
            content=ft.Container(
                width=420,
                content=ft.Column([
                    ft.Text(t("tutorial_intro"), size=14),
                    *[
                        ft.Row([
                            ft.Icon(icone, color=COR, size=22),
                            ft.Text(texto, size=13, expand=True),
                        ], vertical_alignment=ft.CrossAxisAlignment.START)
                        for icone, texto in passos
                    ],
                ], spacing=12, scroll=ft.ScrollMode.AUTO, tight=True),
            ),
            actions=[ft.TextButton(t("tutorial_ok"), on_click=fechar_tutorial)],
            actions_alignment=ft.MainAxisAlignment.END,
        ))

    def menu_definicoes():
        itens = [
            ft.PopupMenuItem(
                content=ft.Text("🇬🇧 English" if sessao["idioma"] == "pt" else "🇵🇹 Português"),
                on_click=mudar_idioma,
            ),
            ft.PopupMenuItem(
                content=ft.Text(t("tutorial")),
                icon=ft.Icons.HELP_OUTLINE,
                on_click=mostrar_tutorial,
            ),
            ft.PopupMenuItem(
                content=ft.Text(t("sair")),
                icon=ft.Icons.LOGOUT,
                on_click=sair,
            ),
        ]
        if not e_admin():
            itens.append(ft.PopupMenuItem(
                content=ft.Text(t("apagar_conta"), color=ft.Colors.RED_600),
                icon=ft.Icons.DELETE_FOREVER,
                on_click=pedir_apagar_conta,
            ))
        return ft.PopupMenuButton(
            icon=ft.Icons.SETTINGS,  # ou ft.Icons.MORE_VERT para os três pontinhos
            icon_color=COR,
            items=itens,
        )

    def cabecalho_app():
        return [
            ft.Row([ft.Container(expand=True), botao_idioma()]),
            centro(ft.Text("☕ Sip & Score 🍪", size=32, weight=ft.FontWeight.BOLD, color=COR)),
            centro(ft.Text(t("subtitulo"), size=14, color="#8B6F5A")),
        ]

    # --- LOGIN ---
    campo_user = campo(ft.Icons.PERSON_OUTLINE)
    campo_pin = campo(ft.Icons.LOCK_OUTLINE, password=True, can_reveal_password=True, on_submit=lambda e: fazer_login(e))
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
        guardar_sessao(nome.lower())
        mostrar_ecra_principal()
        if not utilizador_db.get("tutorial_visto"):
            mostrar_tutorial()

    # --- REGISTO ---
    reg_user = campo(ft.Icons.PERSON_OUTLINE)
    reg_pin = campo(ft.Icons.LOCK_OUTLINE, password=True, can_reveal_password=True,
                    on_submit=lambda e: criar_conta(e))
    reg_seg = campo(ft.Icons.HELP_OUTLINE, on_submit=lambda e: criar_conta(e))
    reg_msg = ft.Text(color=ft.Colors.RED_600, size=14)

    def nome_existe(nome):
        res = supabase.table("utilizadores").select("id").eq("nome_chave", nome.lower()).execute()
        return bool(res.data)

    def verificar_nome_reg(e):
        nome = " ".join(reg_user.value.split())
        reg_msg.color = ft.Colors.RED_600
        reg_msg.value = t("err_nome_existe") if nome and nome_existe(nome) else ""
        page.update()

    reg_user.on_blur = verificar_nome_reg

    def criar_conta(e):
        nome = " ".join(reg_user.value.split())
        pin = reg_pin.value.strip()
        seguranca = reg_seg.value.strip()
        reg_msg.color = ft.Colors.RED_600

        if not nome or not pin or not seguranca:
            reg_msg.value = t("err_campos"); page.update(); return
        if nome_existe(nome):
            reg_msg.value = t("err_nome_existe"); reg_user.focus(); page.update(); return
        if not password_segura(pin):
            reg_msg.value = t("err_pass_fraca"); page.update(); return

        supabase.table("utilizadores").insert({
            "nome_chave": nome.lower(), "nome_original": nome,
            "pin": encriptar_texto(pin), "palavra_seguranca": encriptar_texto(seguranca),
            "tutorial_visto": False
        }).execute()

        sessao["utilizador"] = nome
        reg_user.value, reg_pin.value, reg_seg.value, reg_msg.value = "", "", "", ""
        guardar_sessao(nome.lower())
        mostrar_ecra_principal()
        mostrar_tutorial()

    def mostrar_ecra_registo(e=None):
        ecra_atual[0] = "registo"
        reg_user.label, reg_pin.label, reg_seg.label = t("user"), t("pin"), t("rec")
        reg_msg.value = ""
        page.clean()
        page.add(com_fundo(
            *cabecalho_app(),
            centro(ft.Text(t("registo_titulo"), size=18, weight=ft.FontWeight.W_600)),
            reg_user, reg_pin, reg_seg, reg_msg,
            ft.Button(t("criar_conta"), style=estilo_cheio(), width=400, height=45, on_click=criar_conta),
            ft.TextButton(t("voltar_login"), on_click=lambda ev: mostrar_ecra_login()),
            centrado=True,
        ))
        page.update()

    # --- RECUPERAR ---
    def mostrar_ecra_recuperar(e=None):
        ecra_atual[0] = "recuperar"
        rec_user = campo(ft.Icons.PERSON_OUTLINE, label=t("user"), value=campo_user.value)
        rec_seg = campo(ft.Icons.HELP_OUTLINE, label=t("rec"))
        rec_pin = campo(ft.Icons.LOCK_OUTLINE, label=t("rec_novo_pin"), password=True, can_reveal_password=True)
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
            mensagem_erro.color = COR; mensagem_erro.value = t("pin_alterado")
            mostrar_ecra_login()

        page.clean()
        page.add(com_fundo(
            ft.Row([ft.Container(expand=True), botao_idioma()]),
            ft.Text(t("rec_titulo"), size=26, weight=ft.FontWeight.BOLD, color=COR),
            rec_user, rec_seg, rec_pin, rec_msg,
            ft.Button(t("guardar_pin"), style=estilo_cheio(), width=400, height=45, on_click=redefinir),
            ft.TextButton(t("voltar_login"), on_click=lambda ev: mostrar_ecra_login()),
            centrado=True,
        ))
        page.update()

    def mostrar_ecra_login():
        ecra_atual[0] = "login"
        campo_user.label = t("user")
        campo_pin.label = t("pin")
        if mensagem_erro.value in ["Palavra-passe incorreta!", "Incorrect password!"]:
            mensagem_erro.value = t("err_pin_inc")
        elif mensagem_erro.value in ["Preencha o nome e a palavra-passe.", "Please enter your username and password."]:
            mensagem_erro.value = t("err_vazio")
        page.clean()
        page.add(com_fundo(
            *cabecalho_app(),
            centro(ft.Text(t("bem_vindo"), size=18, weight=ft.FontWeight.W_600, text_align=ft.TextAlign.CENTER)),
            campo_user, campo_pin, mensagem_erro,
            ft.Button(t("entrar"), style=estilo_cheio(), width=400, height=45, on_click=fazer_login),
            ft.OutlinedButton(t("sem_conta"), style=estilo_contorno(), width=400, height=45, on_click=mostrar_ecra_registo),
            ft.TextButton(t("esqueci"), on_click=mostrar_ecra_recuperar),
            centrado=True,
        ))
        page.update()

    # --- ECRÃ PRINCIPAL ---
    dropdown_produto = ft.Dropdown(border_radius=10, expand=True)
    novo_prod_nome = ft.TextField(border_radius=10)
    novo_prod_cat = ft.Dropdown(border_radius=10, expand=True, value="Bebida Fria")
    novo_prod_epoca = ft.Dropdown(border_radius=10, expand=True, value="Anual")
    msg_novo_prod = ft.Text(color=ft.Colors.RED_600, size=12)
    msg_admin = ft.Text(size=12, color=ft.Colors.RED_600)
    pendente_apagar = [None]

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

    txt_add_titulo = ft.Text(weight=ft.FontWeight.BOLD, color=COR)
    btn_guardar_menu = ft.Button("Guardar", bgcolor=COR, color=ft.Colors.WHITE, on_click=guardar_novo_produto)
    btn_fechar_menu = ft.TextButton("Fechar", on_click=lambda e: setattr(painel_novo_produto, "visible", False) or page.update())

    painel_novo_produto = ft.Container(
        visible=False, bgcolor="#F3E9DD", padding=12, border_radius=10, border=ft.Border.all(1, COR),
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
        painel_review.visible = True
        page.update()

    def cancelar_edicao(e=None):
        id_edicao[0] = None
        dropdown_produto.value, comentario.value = None, ""
        botao_publicar.content = ft.Text(t("publicar"))
        botao_publicar.bgcolor = COR
        botao_cancelar.visible = False
        painel_review.visible = False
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

            autor = r["utilizador"]
            if autor == TEXTOS["pt"]["conta_eliminada"]:
                autor = t("conta_eliminada")

            acoes = ft.Row(spacing=0)
            if r["utilizador"].lower() == nome_logado:
                acoes.controls = [
                    ft.IconButton(icon=ft.Icons.EDIT, icon_color=COR, on_click=lambda e, rev=r: iniciar_edicao(rev)),
                    ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED_600, on_click=lambda e, rid=r["id"]: apagar_review(rid))
                ]
            elif e_admin():
                acoes.controls = [
                    ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED_600, on_click=lambda e, rid=r["id"]: apagar_review(rid))
                ]
            lista_visual.controls.append(ft.Container(
                bgcolor="#FBF6EF", border=ft.Border.all(1, COR), border_radius=12, padding=12,
                content=ft.Column([
                    ft.Row([ft.Text(r["produto"], weight=ft.FontWeight.BOLD, size=15, color=COR, expand=True), ft.Text("⭐" * int(r["nota"])), acoes]),
                    ft.Text(f"{t(info_prod['categoria'])} ({t(info_prod['epoca'])}) • {t('por')} {autor}", size=12, color=ft.Colors.GREY_700),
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
        cancelar_edicao()
        limpar_sessao()
        sessao["utilizador"] = None
        campo_user.value, campo_pin.value, mensagem_erro.value = "", "", ""
        mostrar_ecra_login()

    def pedir_apagar_conta(e):
        if e_admin():
            return

        def confirmar(ev):
            nome_original = sessao["utilizador"]
            supabase.table("reviews").update({"utilizador": TEXTOS["pt"]["conta_eliminada"]}).eq("utilizador", nome_original).execute()
            supabase.table("utilizadores").delete().eq("nome_chave", nome_original.lower()).execute()
            page.pop_dialog()
            sair(None)

        page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text(t("apagar_conta_titulo")),
            content=ft.Text(t("apagar_conta_aviso")),
            actions=[
                ft.TextButton(t("cancelar"), on_click=lambda ev: page.pop_dialog()),
                ft.TextButton(t("apagar_conta_confirmar"), on_click=confirmar, style=ft.ButtonStyle(color=ft.Colors.RED_600)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        ))

    botao_publicar = ft.Button("Publicar", bgcolor=COR, color=ft.Colors.WHITE, expand=True, height=42, on_click=guardar_review)
    botao_cancelar = ft.Button("Cancelar", bgcolor=ft.Colors.GREY_400, color=ft.Colors.BLACK, height=42, visible=False, on_click=cancelar_edicao)
    painel_review = ft.Column(visible=False, spacing=6)

    
    def mostrar_ecra_principal():
        ecra_atual[0] = "principal"
        page.theme = ft.Theme(font_family="Quicksand")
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

        botoes_produto = [
            dropdown_produto,
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE, icon_color=COR, icon_size=32,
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
        painel_review.controls = [
            ft.Row(botoes_produto),
            msg_admin,
            painel_novo_produto,
            ft.Row([nota, ft.Container(comentario, expand=True)]),
            ft.Row([botao_publicar, botao_cancelar]),
        ]

        page.clean()
        carregar_catalogo()
        page.add(com_fundo(
            ft.Row([
                ft.Text(f"☕ {t('ola')}, {sessao['utilizador']}!", size=18, weight=ft.FontWeight.BOLD, color=COR, expand=True),
                ft.IconButton(icon=ft.Icons.REFRESH, on_click=lambda e: (carregar_catalogo(), atualizar_lista())),
                menu_definicoes(),
            ]),
            ft.Row([
                ft.FilledButton(
                    t("avaliar"), icon=ft.Icons.RATE_REVIEW, style=estilo_cheio(),
                    on_click=lambda e: setattr(painel_review, "visible", not painel_review.visible) or page.update()
                ),
                ft.OutlinedButton(
                    t("filtros"), icon=ft.Icons.FILTER_LIST, style=estilo_contorno(),
                    on_click=lambda e: setattr(painel_filtros, "visible", not painel_filtros.visible) or page.update()
                ),
            ], wrap=True),
            painel_review,
            painel_filtros,
            lista_visual,
            scroll=False,
            page_ref=page,
        ))
        atualizar_lista()

    nome_guardado = await prefs.get("sessao_user")
    utilizador_db = None
    if nome_guardado:
        try:
            res = supabase.table("utilizadores").select("*").eq("nome_chave", nome_guardado).execute()
            utilizador_db = next(iter(res.data), None)
        except Exception as ex:
            print("ERRO SESSAO:", repr(ex), flush=True)

    if utilizador_db:
        sessao["utilizador"] = utilizador_db["nome_original"]
        mostrar_ecra_principal()
        if not utilizador_db.get("tutorial_visto"):
            mostrar_tutorial()
    else:
        mostrar_ecra_login()


ft.run(
    main,
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8000)),
    assets_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
)
