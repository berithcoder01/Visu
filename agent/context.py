"""
context.py — Captura o contexto atual da tela
Combina: posição do mouse, elemento sob o cursor (AT-SPI),
janela ativa, título, e screenshot em base64.
"""

import base64
import subprocess
import tempfile
import os

# ─── Janela ativa ────────────────────────────────────────────────────────────

def obter_janela_ativa():
    try:
        titulo = subprocess.check_output(
            ["xdotool", "getactivewindow", "getwindowname"],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        return titulo
    except Exception:
        return "desconhecida"


def obter_nome_app_ativo():
    try:
        wid = subprocess.check_output(
            ["xdotool", "getactivewindow"],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        pid = subprocess.check_output(
            ["xdotool", "getwindowpid", wid],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        nome = subprocess.check_output(
            ["ps", "-p", pid, "-o", "comm="],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        return nome
    except Exception:
        return "desconhecido"


# ─── Mouse ───────────────────────────────────────────────────────────────────

def obter_posicao_mouse():
    try:
        saida = subprocess.check_output(
            ["xdotool", "getmouselocation", "--shell"],
            stderr=subprocess.DEVNULL
        ).decode()
        dados = {}
        for linha in saida.strip().splitlines():
            if "=" in linha:
                k, v = linha.split("=", 1)
                dados[k] = v
        x = dados.get("X", "?")
        y = dados.get("Y", "?")
        return x, y
    except Exception:
        return "?", "?"


# ─── AT-SPI (elemento sob o cursor) ─────────────────────────────────────────

def obter_elemento_sob_cursor():
    """
    Usa pyatspi para descobrir qual elemento de UI está sob o cursor do mouse.
    Retorna descrição textual do elemento.
    """
    try:
        import pyatspi
        desktop = pyatspi.Registry.getDesktop(0)
        mouse_pos = obter_posicao_mouse()
        x, y = int(mouse_pos[0]), int(mouse_pos[1])

        for app in desktop:
            if app is None:
                continue
            try:
                componente = app.queryComponent()
                if componente:
                    acessivel = componente.getAccessibleAtPoint(x, y, pyatspi.DESKTOP_COORDS)
                    if acessivel:
                        role = acessivel.getRoleName()
                        nome = acessivel.name or ""
                        desc = acessivel.description or ""
                        return f"{role}: '{nome}'" + (f" ({desc})" if desc else "")
            except Exception:
                continue
        return "nenhum elemento identificado"
    except ImportError:
        return "AT-SPI não disponível (instale python3-pyatspi)"
    except Exception as e:
        return f"erro AT-SPI: {str(e)}"


# ─── Screenshot ──────────────────────────────────────────────────────────────

def capturar_screenshot_base64():
    try:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            caminho = f.name
        subprocess.run(
            ["scrot", "--focused", caminho],
            stderr=subprocess.DEVNULL,
            timeout=3
        )
        with open(caminho, "rb") as f:
            dados = base64.b64encode(f.read()).decode()
        os.unlink(caminho)
        return dados
    except Exception:
        return None


# ─── Contexto completo ───────────────────────────────────────────────────────

def capturar_contexto(incluir_screenshot=True):
    """
    Retorna um dicionário com todo o contexto atual da tela.
    """
    x, y = obter_posicao_mouse()
    janela = obter_janela_ativa()
    app = obter_nome_app_ativo()
    elemento = obter_elemento_sob_cursor()
    screenshot = capturar_screenshot_base64() if incluir_screenshot else None

    return {
        "janela_ativa": janela,
        "aplicativo": app,
        "mouse_x": x,
        "mouse_y": y,
        "elemento_sob_cursor": elemento,
        "screenshot_base64": screenshot,
    }


def contexto_para_texto(ctx):
    """
    Converte o contexto em texto legível para o prompt do Claude.
    """
    return (
        f"Aplicativo ativo: {ctx['aplicativo']}\n"
        f"Título da janela: {ctx['janela_ativa']}\n"
        f"Posição do mouse: x={ctx['mouse_x']}, y={ctx['mouse_y']}\n"
        f"Elemento sob o cursor: {ctx['elemento_sob_cursor']}"
    )
