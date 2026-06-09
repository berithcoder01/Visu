"""
focus.py — Foco em elementos de interface via AT-SPI
Permite navegar e focar em botões, caixas de texto, listas, etc.
sem usar o mouse.
"""

import subprocess

try:
    import pyatspi
    ATSPI_DISPONIVEL = True
except ImportError:
    ATSPI_DISPONIVEL = False


# ─── Tipos de elementos que o usuário pode pedir ────────────────────────────

ROLES_MAPEADOS = {
    "botão":          [pyatspi.ROLE_PUSH_BUTTON if ATSPI_DISPONIVEL else None],
    "button":         [pyatspi.ROLE_PUSH_BUTTON if ATSPI_DISPONIVEL else None],
    "caixa de texto": [pyatspi.ROLE_TEXT if ATSPI_DISPONIVEL else None,
                       pyatspi.ROLE_ENTRY if ATSPI_DISPONIVEL else None],
    "campo":          [pyatspi.ROLE_TEXT if ATSPI_DISPONIVEL else None,
                       pyatspi.ROLE_ENTRY if ATSPI_DISPONIVEL else None],
    "input":          [pyatspi.ROLE_TEXT if ATSPI_DISPONIVEL else None,
                       pyatspi.ROLE_ENTRY if ATSPI_DISPONIVEL else None],
    "lista":          [pyatspi.ROLE_LIST if ATSPI_DISPONIVEL else None,
                       pyatspi.ROLE_LIST_BOX if ATSPI_DISPONIVEL else None],
    "menu":           [pyatspi.ROLE_MENU if ATSPI_DISPONIVEL else None,
                       pyatspi.ROLE_MENU_BAR if ATSPI_DISPONIVEL else None],
    "link":           [pyatspi.ROLE_LINK if ATSPI_DISPONIVEL else None],
    "checkbox":       [pyatspi.ROLE_CHECK_BOX if ATSPI_DISPONIVEL else None],
    "aba":            [pyatspi.ROLE_PAGE_TAB if ATSPI_DISPONIVEL else None],
    "tab":            [pyatspi.ROLE_PAGE_TAB if ATSPI_DISPONIVEL else None],
    "árvore":         [pyatspi.ROLE_TREE if ATSPI_DISPONIVEL else None,
                       pyatspi.ROLE_TREE_TABLE if ATSPI_DISPONIVEL else None],
}


# ─── Listar elementos da janela ativa ───────────────────────────────────────

def listar_elementos_janela(tipo: str = None) -> str:
    """
    Lista elementos interativos da janela ativa.
    Se `tipo` for especificado, filtra por tipo (botão, campo, etc.).
    """
    if not ATSPI_DISPONIVEL:
        return "AT-SPI não disponível. Instale: sudo apt install python3-pyatspi"

    try:
        desktop = pyatspi.Registry.getDesktop(0)
        roles_filtro = ROLES_MAPEADOS.get(tipo.lower(), []) if tipo else None

        elementos = []
        _coletar_elementos(desktop, elementos, roles_filtro, profundidade=0, max_prof=8)

        if not elementos:
            return f"Nenhum elemento do tipo '{tipo}' encontrado na janela."

        linhas = [f"Elementos encontrados ({len(elementos)}):"]
        for i, (nome, role, _) in enumerate(elementos[:15], 1):
            linhas.append(f"  {i}. {role}: '{nome}'")

        if len(elementos) > 15:
            linhas.append(f"  ... e mais {len(elementos) - 15} elementos.")

        return "\n".join(linhas)

    except Exception as e:
        return f"Erro ao listar elementos: {e}"


def _coletar_elementos(nodo, resultado: list, roles_filtro, profundidade: int, max_prof: int):
    if profundidade > max_prof:
        return
    if nodo is None:
        return

    try:
        role = nodo.getRole()
        nome = nodo.name or ""

        incluir = True
        if roles_filtro:
            incluir = role in roles_filtro
        else:
            # Por padrão, mostra só elementos interativos
            roles_interativos = {
                pyatspi.ROLE_PUSH_BUTTON, pyatspi.ROLE_TEXT,
                pyatspi.ROLE_ENTRY, pyatspi.ROLE_LIST,
                pyatspi.ROLE_MENU, pyatspi.ROLE_LINK,
                pyatspi.ROLE_CHECK_BOX, pyatspi.ROLE_PAGE_TAB,
                pyatspi.ROLE_TREE, pyatspi.ROLE_COMBO_BOX,
            }
            incluir = role in roles_interativos and bool(nome)

        if incluir and nome:
            resultado.append((nome, nodo.getRoleName(), nodo))

        for i in range(nodo.childCount):
            filho = nodo.getChildAtIndex(i)
            _coletar_elementos(filho, resultado, roles_filtro, profundidade + 1, max_prof)

    except Exception:
        pass


# ─── Focar em elemento específico ───────────────────────────────────────────

def focar_elemento(nome_ou_tipo: str) -> str:
    """
    Coloca o foco em um elemento da interface pelo nome ou tipo.
    Ex: "caixa de busca", "botão Salvar", "campo de senha"
    """
    if not ATSPI_DISPONIVEL:
        return "AT-SPI não disponível."

    try:
        desktop = pyatspi.Registry.getDesktop(0)
        elementos = []
        _coletar_elementos(desktop, elementos, None, 0, 8)

        termo = nome_ou_tipo.lower()
        candidatos = []

        for nome, role, nodo in elementos:
            if termo in nome.lower() or termo in role.lower():
                candidatos.append((nome, role, nodo))

        if not candidatos:
            return f"Não encontrei elemento com '{nome_ou_tipo}' na tela."

        # Pega o mais relevante (primeiro match)
        nome, role, nodo = candidatos[0]

        try:
            # Tenta focar via AT-SPI
            acao = nodo.queryAction()
            for i in range(acao.nActions):
                if acao.getName(i).lower() in ("activate", "click", "focus"):
                    acao.doAction(i)
                    break
        except Exception:
            # Fallback: clica nas coordenadas do elemento
            try:
                comp = nodo.queryComponent()
                ext = comp.getExtents(pyatspi.DESKTOP_COORDS)
                cx = ext.x + ext.width // 2
                cy = ext.y + ext.height // 2
                subprocess.run(["xdotool", "mousemove", str(cx), str(cy)])
                subprocess.run(["xdotool", "click", "1"])
            except Exception:
                pass

        return f"Foco em: {role} '{nome}'"

    except Exception as e:
        return f"Erro ao focar elemento: {e}"


# ─── Ler elemento em foco ────────────────────────────────────────────────────

def ler_elemento_em_foco() -> str:
    """
    Lê o conteúdo do elemento que está atualmente em foco.
    """
    if not ATSPI_DISPONIVEL:
        return "AT-SPI não disponível."

    try:
        foco = pyatspi.Registry.getDesktop(0)

        # Navega até o elemento com foco
        def encontrar_foco(nodo, prof=0):
            if prof > 10 or nodo is None:
                return None
            try:
                state = nodo.getState()
                if state.contains(pyatspi.STATE_FOCUSED):
                    return nodo
                for i in range(nodo.childCount):
                    filho = nodo.getChildAtIndex(i)
                    resultado = encontrar_foco(filho, prof + 1)
                    if resultado:
                        return resultado
            except Exception:
                pass
            return None

        elem = encontrar_foco(foco)
        if not elem:
            return "Nenhum elemento em foco detectado."

        role = elem.getRoleName()
        nome = elem.name or ""

        # Tenta ler texto do elemento
        try:
            texto_iface = elem.queryText()
            texto = texto_iface.getText(0, texto_iface.characterCount)
            if texto:
                return f"{role} '{nome}': {texto[:500]}"
        except Exception:
            pass

        return f"Em foco: {role} '{nome}'"

    except Exception as e:
        return f"Erro: {e}"
