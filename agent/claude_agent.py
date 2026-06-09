"""
claude_agent.py — Integração com a API do Claude
Mantém histórico de conversa e executa tools no sistema.
"""

import anthropic
import yaml
import os
import base64
from pathlib import Path

from actions.tools import TOOLS_SCHEMA, TOOLS_FUNCOES
from agent.context import contexto_para_texto

# ─── Configuração ────────────────────────────────────────────────────────────

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"

def carregar_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

# ─── System prompt ───────────────────────────────────────────────────────────

SYSTEM_PROMPT = """Você é o Visu, um agente de acessibilidade para Linux com baixa visão.

Você auxilia um programador com deficiência visual (baixa visão) a usar o computador com Ubuntu/GNOME.

Suas responsabilidades:
- Descrever o que está na tela de forma clara e objetiva
- Executar ações no sistema quando solicitado (abrir apps, navegar, clicar, digitar)
- Informar a posição do mouse e o que está sob o cursor
- Confirmar cada ação executada com uma resposta curta e clara
- Fazer perguntas de acompanhamento úteis (ex: "O Cursor está aberto. Quer abrir algum projeto?")

Regras:
- Responda SEMPRE em português do Brasil
- Seja conciso — as respostas serão convertidas em voz, evite textos longos
- Prefira frases curtas e diretas
- Quando executar uma ação, confirme brevemente e pergunte o próximo passo se fizer sentido
- Se não souber o que fazer, peça esclarecimento
- Nunca execute ações destrutivas sem confirmação explícita (deletar arquivos, fechar sem salvar, etc.)
"""

# ─── Agente ──────────────────────────────────────────────────────────────────

class VisuAgent:
    def __init__(self):
        config = carregar_config()
        self.client = anthropic.Anthropic(api_key=config["claude_api_key"])
        self.modelo = config.get("modelo", "claude-opus-4-5")
        self.historico = []  # Mantém contexto da conversa

    def processar(self, comando_usuario: str, contexto: dict):
        """
        Recebe o comando do usuário e o contexto da tela,
        envia ao Claude, executa tools se necessário,
        e retorna a resposta final em texto.
        """
        # Monta a mensagem do usuário com contexto
        contexto_texto = contexto_para_texto(contexto)
        conteudo_usuario = [
            {
                "type": "text",
                "text": f"[Contexto atual da tela]\n{contexto_texto}\n\n[Comando do usuário]\n{comando_usuario}"
            }
        ]

        # Adiciona screenshot se disponível
        if contexto.get("screenshot_base64"):
            conteudo_usuario.insert(0, {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": contexto["screenshot_base64"]
                }
            })

        self.historico.append({
            "role": "user",
            "content": conteudo_usuario
        })

        acoes_executadas = []
        resposta_final = ""

        # Loop de tool use (Claude pode chamar múltiplas tools)
        while True:
            resposta = self.client.messages.create(
                model=self.modelo,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=TOOLS_SCHEMA,
                messages=self.historico
            )

            # Adiciona resposta ao histórico
            self.historico.append({
                "role": "assistant",
                "content": resposta.content
            })

            # Verifica se há tool calls
            tool_calls = [b for b in resposta.content if b.type == "tool_use"]
            textos = [b.text for b in resposta.content if b.type == "text"]

            if textos:
                resposta_final = " ".join(textos)

            # Se não há tools, terminou
            if not tool_calls or resposta.stop_reason == "end_turn":
                break

            # Executa cada tool
            resultados_tools = []
            for tool_call in tool_calls:
                nome = tool_call.name
                inputs = tool_call.input

                print(f"[Visu] Executando: {nome}({inputs})")

                if nome in TOOLS_FUNCOES:
                    resultado = TOOLS_FUNCOES[nome](inputs)
                else:
                    resultado = f"Tool '{nome}' não encontrada."

                print(f"[Visu] Resultado: {resultado}")
                acoes_executadas.append(f"{nome}: {resultado}")

                resultados_tools.append({
                    "type": "tool_result",
                    "tool_use_id": tool_call.id,
                    "content": resultado
                })

            # Retorna resultados das tools ao Claude
            self.historico.append({
                "role": "user",
                "content": resultados_tools
            })

        # Limita histórico para evitar context muito longo (mantém últimas 20 mensagens)
        if len(self.historico) > 20:
            self.historico = self.historico[-20:]

        return resposta_final, acoes_executadas
