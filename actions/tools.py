"""
tools.py — Ferramentas que o agente pode executar no sistema
Cada função corresponde a uma "tool" que o Claude pode chamar.
"""

import subprocess
import time
import shutil


# ─── Aplicativos ─────────────────────────────────────────────────────────────

APP_ALIASES = {
    "cursor": ["cursor", "cursor-ide"],
    "vscode": ["code", "vscode"],
    "terminal": ["gnome-terminal", "xterm", "bash"],
    "firefox": ["firefox"],
    "chrome": ["google-chrome", "chromium-browser"],
    "nautilus": ["nautilus"],
    "gedit": ["gedit"],
    "calculadora": ["gnome-calculator"],
}

def abrir_aplicativo(nome: str) -> str:
    """Abre um aplicativo pelo nome."""
    nome_lower = nome.lower().strip()

    # Verifica aliases
    candidatos = APP_ALIASES.get(nome_lower, [nome_lower])

    for candidato in candidatos:
        if shutil.which(candidato):
            subprocess.Popen(
                [candidato],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(1.5)  # Aguarda a janela abrir
            return f"Aplicativo '{candidato}' aberto com sucesso."

    return f"Não encontrei o aplicativo '{nome}' instalado."


def fechar_janela_ativa() -> str:
    """Fecha a janela atualmente em foco."""
    try:
        subprocess.run(["xdotool", "getactivewindow", "windowclose"])
        return "Janela fechada."
    except Exception as e:
        return f"Erro ao fechar janela: {e}"


def listar_janelas_abertas() -> str:
    """Lista todas as janelas abertas."""
    try:
        saida = subprocess.check_output(
            ["wmctrl", "-l"], stderr=subprocess.DEVNULL
        ).decode().strip()
        janelas = []
        for linha in saida.splitlines():
            partes = linha.split(None, 3)
            if len(partes) >= 4:
                janelas.append(partes[3])
        if janelas:
            return "Janelas abertas: " + ", ".join(janelas)
        return "Nenhuma janela encontrada."
    except Exception as e:
        return f"Erro ao listar janelas: {e}"


def focar_janela(titulo: str) -> str:
    """Coloca em foco a janela que contém o título especificado."""
    try:
        subprocess.run(
            ["wmctrl", "-a", titulo],
            stderr=subprocess.DEVNULL
        )
        return f"Janela '{titulo}' em foco."
    except Exception as e:
        return f"Erro ao focar janela: {e}"


# ─── Mouse ───────────────────────────────────────────────────────────────────

def mover_mouse(x: int, y: int) -> str:
    """Move o mouse para as coordenadas especificadas."""
    try:
        subprocess.run(["xdotool", "mousemove", str(x), str(y)])
        return f"Mouse movido para x={x}, y={y}."
    except Exception as e:
        return f"Erro ao mover mouse: {e}"


def clicar_mouse(botao: str = "esquerdo") -> str:
    """Clica com o mouse na posição atual."""
    mapa = {"esquerdo": "1", "meio": "2", "direito": "3"}
    btn = mapa.get(botao.lower(), "1")
    try:
        subprocess.run(["xdotool", "click", btn])
        return f"Clique {botao} executado."
    except Exception as e:
        return f"Erro ao clicar: {e}"


def duplo_clique() -> str:
    """Executa duplo clique na posição atual do mouse."""
    try:
        subprocess.run(["xdotool", "click", "--repeat", "2", "1"])
        return "Duplo clique executado."
    except Exception as e:
        return f"Erro: {e}"


# ─── Teclado ─────────────────────────────────────────────────────────────────

def digitar_texto(texto: str) -> str:
    """Digita o texto especificado na janela ativa."""
    try:
        subprocess.run(["xdotool", "type", "--clearmodifiers", "--", texto])
        return f"Texto digitado: '{texto}'"
    except Exception as e:
        return f"Erro ao digitar: {e}"


def pressionar_tecla(tecla: str) -> str:
    """
    Pressiona uma tecla ou combinação.
    Exemplos: 'Return', 'ctrl+s', 'alt+F4', 'Tab', 'Escape'
    """
    try:
        subprocess.run(["xdotool", "key", "--clearmodifiers", tecla])
        return f"Tecla '{tecla}' pressionada."
    except Exception as e:
        return f"Erro ao pressionar tecla: {e}"


# ─── Tela / Navegação ────────────────────────────────────────────────────────

def rolar_tela(direcao: str = "baixo", quantidade: int = 3) -> str:
    """Rola a tela para cima ou para baixo."""
    botao = "5" if direcao.lower() == "baixo" else "4"
    try:
        for _ in range(quantidade):
            subprocess.run(["xdotool", "click", botao])
        return f"Tela rolada para {direcao}."
    except Exception as e:
        return f"Erro ao rolar: {e}"


def abrir_url(url: str) -> str:
    """Abre uma URL no navegador padrão."""
    if not url.startswith("http"):
        url = "https://" + url
    try:
        subprocess.Popen(
            ["xdg-open", url],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return f"Abrindo {url} no navegador."
    except Exception as e:
        return f"Erro ao abrir URL: {e}"


def tirar_screenshot_janela_ativa() -> str:
    """Tira um screenshot da janela ativa (para debug)."""
    try:
        subprocess.run(["scrot", "--focused", "/tmp/visu_screenshot.png"])
        return "Screenshot salvo em /tmp/visu_screenshot.png"
    except Exception as e:
        return f"Erro: {e}"


# ─── Código e arquivos ───────────────────────────────────────────────────────

def ler_arquivo_codigo(caminho: str) -> str:
    from actions.code_reader import ler_arquivo
    return ler_arquivo(caminho)

def listar_projeto(caminho: str = ".") -> str:
    from actions.code_reader import listar_arvore_projeto
    return listar_arvore_projeto(caminho)

def buscar_no_codigo(termo: str, caminho: str = ".") -> str:
    from actions.code_reader import buscar_no_projeto
    return buscar_no_projeto(termo, caminho)

def detectar_projeto_cursor() -> str:
    from actions.code_reader import obter_projeto_ativo_cursor
    return obter_projeto_ativo_cursor()


# ─── Foco em elementos ───────────────────────────────────────────────────────

def focar_elemento_ui(nome_ou_tipo: str) -> str:
    from actions.focus import focar_elemento
    return focar_elemento(nome_ou_tipo)

def listar_elementos_ui(tipo: str = None) -> str:
    from actions.focus import listar_elementos_janela
    return listar_elementos_janela(tipo)

def ler_foco_atual() -> str:
    from actions.focus import ler_elemento_em_foco
    return ler_elemento_em_foco()


# ─── Monitor de tela ────────────────────────────────────────────────────────

def ativar_descricao_automatica() -> str:
    from agent.screen_monitor import obter_monitor
    obter_monitor().iniciar()
    return "Descrição automática de tela ativada. Vou avisar quando você trocar de janela."

def desativar_descricao_automatica() -> str:
    from agent.screen_monitor import obter_monitor
    obter_monitor().parar()
    return "Descrição automática desativada."


# ─── Mapa de ferramentas para o Claude ───────────────────────────────────────

TOOLS_SCHEMA = [
    {
        "name": "abrir_aplicativo",
        "description": "Abre um aplicativo pelo nome. Use para abrir o Cursor, Firefox, Terminal, VSCode, etc.",
        "input_schema": {
            "type": "object",
            "properties": {
                "nome": {"type": "string", "description": "Nome do aplicativo a abrir"}
            },
            "required": ["nome"]
        }
    },
    {
        "name": "fechar_janela_ativa",
        "description": "Fecha a janela que está em foco no momento.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "listar_janelas_abertas",
        "description": "Lista todas as janelas abertas no sistema.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "focar_janela",
        "description": "Coloca em foco a janela que contém o título especificado.",
        "input_schema": {
            "type": "object",
            "properties": {
                "titulo": {"type": "string", "description": "Parte do título da janela"}
            },
            "required": ["titulo"]
        }
    },
    {
        "name": "mover_mouse",
        "description": "Move o cursor do mouse para coordenadas específicas na tela.",
        "input_schema": {
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Coordenada horizontal"},
                "y": {"type": "integer", "description": "Coordenada vertical"}
            },
            "required": ["x", "y"]
        }
    },
    {
        "name": "clicar_mouse",
        "description": "Clica com o mouse na posição atual.",
        "input_schema": {
            "type": "object",
            "properties": {
                "botao": {"type": "string", "description": "esquerdo, direito ou meio", "default": "esquerdo"}
            }
        }
    },
    {
        "name": "duplo_clique",
        "description": "Executa um duplo clique na posição atual do mouse.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "digitar_texto",
        "description": "Digita um texto na janela ativa, como se o usuário estivesse digitando.",
        "input_schema": {
            "type": "object",
            "properties": {
                "texto": {"type": "string", "description": "Texto a ser digitado"}
            },
            "required": ["texto"]
        }
    },
    {
        "name": "pressionar_tecla",
        "description": "Pressiona uma tecla ou combinação. Ex: Return, ctrl+s, alt+F4, Tab, Escape, ctrl+c",
        "input_schema": {
            "type": "object",
            "properties": {
                "tecla": {"type": "string", "description": "Tecla ou combinação no formato xdotool"}
            },
            "required": ["tecla"]
        }
    },
    {
        "name": "rolar_tela",
        "description": "Rola a página ou tela para cima ou para baixo.",
        "input_schema": {
            "type": "object",
            "properties": {
                "direcao": {"type": "string", "description": "cima ou baixo", "default": "baixo"},
                "quantidade": {"type": "integer", "description": "Número de rolagens", "default": 3}
            }
        }
    },
    {
        "name": "abrir_url",
        "description": "Abre uma URL no navegador padrão.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL a abrir, com ou sem https://"}
            },
            "required": ["url"]
        }
    },
]

TOOLS_SCHEMA += [
    {
        "name": "ler_arquivo_codigo",
        "description": "Lê o conteúdo de um arquivo de código. O Claude vai ler e pode resumir, explicar ou encontrar partes específicas.",
        "input_schema": {
            "type": "object",
            "properties": {
                "caminho": {"type": "string", "description": "Caminho do arquivo, ex: ~/projeto/main.py ou só o nome main.py"}
            },
            "required": ["caminho"]
        }
    },
    {
        "name": "listar_projeto",
        "description": "Lista a árvore de arquivos de um projeto. Use para entender a estrutura do projeto aberto.",
        "input_schema": {
            "type": "object",
            "properties": {
                "caminho": {"type": "string", "description": "Caminho da pasta do projeto. Use '.' para o diretório atual.", "default": "."}
            }
        }
    },
    {
        "name": "buscar_no_codigo",
        "description": "Busca uma função, classe, variável ou qualquer termo nos arquivos do projeto.",
        "input_schema": {
            "type": "object",
            "properties": {
                "termo": {"type": "string", "description": "O que buscar: nome de função, classe, variável, etc."},
                "caminho": {"type": "string", "description": "Pasta onde buscar. Use '.' para o projeto atual.", "default": "."}
            },
            "required": ["termo"]
        }
    },
    {
        "name": "focar_elemento_ui",
        "description": "Coloca o foco em um elemento da interface gráfica pelo nome ou tipo. Ex: 'caixa de busca', 'botão Salvar', 'campo de senha'",
        "input_schema": {
            "type": "object",
            "properties": {
                "nome_ou_tipo": {"type": "string", "description": "Nome ou tipo do elemento a focar"}
            },
            "required": ["nome_ou_tipo"]
        }
    },
    {
        "name": "listar_elementos_ui",
        "description": "Lista os elementos interativos visíveis na janela atual: botões, campos, listas, etc.",
        "input_schema": {
            "type": "object",
            "properties": {
                "tipo": {"type": "string", "description": "Filtrar por tipo: botão, campo, lista, menu, aba, link. Deixe vazio para todos."}
            }
        }
    },
    {
        "name": "ler_foco_atual",
        "description": "Lê o conteúdo do elemento que está atualmente em foco na interface.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "ativar_descricao_automatica",
        "description": "Ativa a descrição automática de tela: o Visu vai falar automaticamente quando o usuário trocar de janela.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "desativar_descricao_automatica",
        "description": "Desativa a descrição automática de tela.",
        "input_schema": {"type": "object", "properties": {}}
    },
]

TOOLS_FUNCOES = {
    "abrir_aplicativo":           lambda inp: abrir_aplicativo(inp["nome"]),
    "fechar_janela_ativa":        lambda inp: fechar_janela_ativa(),
    "listar_janelas_abertas":     lambda inp: listar_janelas_abertas(),
    "focar_janela":               lambda inp: focar_janela(inp["titulo"]),
    "mover_mouse":                lambda inp: mover_mouse(inp["x"], inp["y"]),
    "clicar_mouse":               lambda inp: clicar_mouse(inp.get("botao", "esquerdo")),
    "duplo_clique":               lambda inp: duplo_clique(),
    "digitar_texto":              lambda inp: digitar_texto(inp["texto"]),
    "pressionar_tecla":           lambda inp: pressionar_tecla(inp["tecla"]),
    "rolar_tela":                 lambda inp: rolar_tela(inp.get("direcao", "baixo"), inp.get("quantidade", 3)),
    "abrir_url":                  lambda inp: abrir_url(inp["url"]),
    "ler_arquivo_codigo":         lambda inp: ler_arquivo_codigo(inp["caminho"]),
    "listar_projeto":             lambda inp: listar_projeto(inp.get("caminho", ".")),
    "buscar_no_codigo":           lambda inp: buscar_no_codigo(inp["termo"], inp.get("caminho", ".")),
    "focar_elemento_ui":          lambda inp: focar_elemento_ui(inp["nome_ou_tipo"]),
    "listar_elementos_ui":        lambda inp: listar_elementos_ui(inp.get("tipo")),
    "ler_foco_atual":             lambda inp: ler_foco_atual(),
    "ativar_descricao_automatica":  lambda inp: ativar_descricao_automatica(),
    "desativar_descricao_automatica": lambda inp: desativar_descricao_automatica(),
}
