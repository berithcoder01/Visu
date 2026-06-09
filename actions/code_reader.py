"""
code_reader.py — Leitura inteligente de arquivos e projetos
O Claude lê, resume e explica o código — não só lê linha por linha.
"""

import os
import subprocess
from pathlib import Path

# Extensões de código reconhecidas
EXTENSOES_CODIGO = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".c", ".cpp", ".h",
    ".cs", ".go", ".rs", ".rb", ".php", ".swift", ".kt", ".vue",
    ".html", ".css", ".scss", ".json", ".yaml", ".yml", ".toml",
    ".sh", ".bash", ".md", ".txt", ".env", ".gitignore"
}

EXTENSOES_IGNORAR = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".woff", ".woff2",
    ".ttf", ".eot", ".mp3", ".mp4", ".zip", ".tar", ".gz", ".lock",
    ".pyc", ".pyo", ".class", ".o", ".so", ".dll", ".exe"
}

PASTAS_IGNORAR = {
    "node_modules", ".git", "__pycache__", ".venv", "venv",
    "dist", "build", ".next", ".nuxt", "coverage", ".pytest_cache"
}


# ─── Leitura de arquivo ──────────────────────────────────────────────────────

def ler_arquivo(caminho: str) -> str:
    """
    Lê o conteúdo de um arquivo de código.
    Retorna o conteúdo ou mensagem de erro.
    """
    try:
        path = Path(caminho).expanduser().resolve()

        if not path.exists():
            # Tenta encontrar o arquivo por nome parcial no diretório atual
            encontrado = _buscar_arquivo_por_nome(str(path.name))
            if encontrado:
                path = Path(encontrado)
            else:
                return f"Arquivo não encontrado: {caminho}"

        if path.suffix.lower() in EXTENSOES_IGNORAR:
            return f"Arquivo binário, não é possível ler: {caminho}"

        tamanho = path.stat().st_size
        if tamanho > 500_000:  # 500KB limite
            return f"Arquivo muito grande ({tamanho // 1024}KB). Peça uma seção específica."

        conteudo = path.read_text(encoding="utf-8", errors="replace")
        linhas = conteudo.splitlines()
        total = len(linhas)

        return f"[Arquivo: {path.name} | {total} linhas]\n\n{conteudo}"

    except Exception as e:
        return f"Erro ao ler arquivo: {e}"


def ler_trecho_arquivo(caminho: str, linha_inicio: int, linha_fim: int) -> str:
    """Lê um trecho específico do arquivo (intervalo de linhas)."""
    try:
        path = Path(caminho).expanduser().resolve()
        linhas = path.read_text(encoding="utf-8", errors="replace").splitlines()
        trecho = linhas[linha_inicio - 1:linha_fim]
        return "\n".join(f"{linha_inicio + i}: {l}" for i, l in enumerate(trecho))
    except Exception as e:
        return f"Erro ao ler trecho: {e}"


def _buscar_arquivo_por_nome(nome: str, raiz: str = ".") -> str | None:
    """Busca um arquivo pelo nome (parcial) a partir de um diretório."""
    try:
        for dirpath, _, arquivos in os.walk(raiz):
            if any(p in dirpath for p in PASTAS_IGNORAR):
                continue
            for arq in arquivos:
                if nome.lower() in arq.lower():
                    return os.path.join(dirpath, arq)
    except Exception:
        pass
    return None


# ─── Árvore do projeto ───────────────────────────────────────────────────────

def listar_arvore_projeto(caminho: str = ".", profundidade: int = 3) -> str:
    """
    Lista a estrutura de arquivos de um projeto de forma legível.
    Ignora pastas como node_modules, .git, etc.
    """
    try:
        raiz = Path(caminho).expanduser().resolve()
        if not raiz.exists():
            return f"Diretório não encontrado: {caminho}"

        linhas = [f"Projeto: {raiz.name}/"]
        _construir_arvore(raiz, linhas, "", profundidade, 0)

        return "\n".join(linhas)

    except Exception as e:
        return f"Erro ao listar projeto: {e}"


def _construir_arvore(path: Path, linhas: list, prefixo: str, max_prof: int, prof: int):
    if prof >= max_prof:
        return

    try:
        itens = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
    except PermissionError:
        return

    itens_filtrados = [
        item for item in itens
        if item.name not in PASTAS_IGNORAR
        and not item.name.startswith(".")
        and (item.is_dir() or item.suffix.lower() not in EXTENSOES_IGNORAR)
    ]

    for i, item in enumerate(itens_filtrados):
        ultimo = i == len(itens_filtrados) - 1
        conector = "└── " if ultimo else "├── "
        extensao = "" if item.is_dir() else ""

        if item.is_dir():
            linhas.append(f"{prefixo}{conector}{item.name}/")
            novo_prefixo = prefixo + ("    " if ultimo else "│   ")
            _construir_arvore(item, linhas, novo_prefixo, max_prof, prof + 1)
        else:
            tamanho = item.stat().st_size
            info = f" ({tamanho // 1024}KB)" if tamanho > 10240 else ""
            linhas.append(f"{prefixo}{conector}{item.name}{info}")


# ─── Busca no código ─────────────────────────────────────────────────────────

def buscar_no_projeto(termo: str, caminho: str = ".") -> str:
    """
    Busca um termo (função, classe, variável) nos arquivos do projeto.
    Retorna os arquivos e linhas onde foi encontrado.
    """
    try:
        raiz = Path(caminho).expanduser().resolve()
        resultados = []

        for dirpath, dirs, arquivos in os.walk(raiz):
            # Remove pastas ignoradas in-place
            dirs[:] = [d for d in dirs if d not in PASTAS_IGNORAR and not d.startswith(".")]

            for arq in arquivos:
                path_arq = Path(dirpath) / arq
                if path_arq.suffix.lower() not in EXTENSOES_CODIGO:
                    continue
                try:
                    linhas = path_arq.read_text(encoding="utf-8", errors="replace").splitlines()
                    for i, linha in enumerate(linhas, 1):
                        if termo.lower() in linha.lower():
                            rel = path_arq.relative_to(raiz)
                            resultados.append(f"{rel}:{i}  →  {linha.strip()}")
                            if len(resultados) >= 20:  # Limite de resultados
                                break
                except Exception:
                    continue

        if not resultados:
            return f"Nenhuma ocorrência de '{termo}' encontrada no projeto."

        return f"Encontrei '{termo}' em {len(resultados)} lugar(es):\n\n" + "\n".join(resultados)

    except Exception as e:
        return f"Erro na busca: {e}"


def obter_projeto_ativo_cursor() -> str:
    """
    Tenta detectar qual projeto está aberto no Cursor/VSCode
    lendo o título da janela ativa.
    """
    try:
        titulo = subprocess.check_output(
            ["xdotool", "getactivewindow", "getwindowname"],
            stderr=subprocess.DEVNULL
        ).decode().strip()

        # Cursor/VSCode colocam o nome da pasta no título
        # Ex: "main.py — meu-projeto — Cursor"
        partes = titulo.split("—")
        if len(partes) >= 2:
            projeto = partes[-2].strip()
            return projeto
        return ""
    except Exception:
        return ""
