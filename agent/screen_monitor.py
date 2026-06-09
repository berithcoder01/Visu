"""
screen_monitor.py — Descrição automática da tela
Monitora trocas de janela e descreve automaticamente o novo contexto.
Roda em thread separada, sem bloquear o agente principal.
"""

import threading
import time
import subprocess
import anthropic
import yaml
from pathlib import Path

from io.tts import falar
from agent.context import capturar_contexto, contexto_para_texto

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"

SYSTEM_DESCRICAO = """Você é o Visu, assistente de acessibilidade para deficiente visual.
O usuário acabou de trocar de janela. Descreva em UMA frase curta e objetiva o que está na tela.
Seja direto: app + o que está mostrando. Ex: "Terminal aberto no diretório do projeto visu."
Máximo 20 palavras. Responda APENAS a descrição, sem saudação."""


class MonitorTela:
    def __init__(self):
        cfg = yaml.safe_load(open(CONFIG_PATH))
        self.client = anthropic.Anthropic(api_key=cfg["claude_api_key"])
        self.modelo = cfg.get("modelo", "claude-haiku-4-5-20251001")  # Haiku para velocidade
        self.ativo = False
        self._thread = None
        self._janela_anterior = ""
        self._lock = threading.Lock()

    def iniciar(self):
        """Inicia o monitoramento em background."""
        if self.ativo:
            return
        self.ativo = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        print("[Monitor] Descrição automática de tela ativada.")

    def parar(self):
        """Para o monitoramento."""
        self.ativo = False
        print("[Monitor] Descrição automática de tela desativada.")

    def _obter_janela_atual(self) -> str:
        try:
            return subprocess.check_output(
                ["xdotool", "getactivewindow", "getwindowname"],
                stderr=subprocess.DEVNULL
            ).decode().strip()
        except Exception:
            return ""

    def _loop(self):
        while self.ativo:
            try:
                janela = self._obter_janela_atual()

                if janela and janela != self._janela_anterior:
                    self._janela_anterior = janela
                    time.sleep(0.8)  # Aguarda a janela carregar

                    # Captura contexto e descreve
                    threading.Thread(
                        target=self._descrever_janela,
                        args=(janela,),
                        daemon=True
                    ).start()

            except Exception as e:
                print(f"[Monitor] Erro: {e}")

            time.sleep(0.5)  # Verifica a cada 500ms

    def _descrever_janela(self, janela: str):
        """Captura contexto e gera descrição via Claude."""
        with self._lock:  # Evita descrições simultâneas
            try:
                ctx = capturar_contexto(incluir_screenshot=True)
                ctx_texto = contexto_para_texto(ctx)

                conteudo = [
                    {"type": "text", "text": f"Contexto:\n{ctx_texto}"}
                ]

                # Adiciona screenshot se disponível
                if ctx.get("screenshot_base64"):
                    conteudo.insert(0, {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": ctx["screenshot_base64"]
                        }
                    })

                resposta = self.client.messages.create(
                    model=self.modelo,
                    max_tokens=100,
                    system=SYSTEM_DESCRICAO,
                    messages=[{"role": "user", "content": conteudo}]
                )

                descricao = resposta.content[0].text.strip()
                if descricao:
                    print(f"[Monitor] {descricao}")
                    falar(descricao)

            except Exception as e:
                print(f"[Monitor] Erro ao descrever: {e}")


# ─── Instância global ────────────────────────────────────────────────────────

_monitor = None

def obter_monitor() -> MonitorTela:
    global _monitor
    if _monitor is None:
        _monitor = MonitorTela()
    return _monitor
