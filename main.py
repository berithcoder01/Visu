#!/usr/bin/env python3
"""
Visu — Agente de Acessibilidade com IA para Linux (Ubuntu/GNOME)
Ativação: pressione a tecla configurada (padrão: F9)
"""

import signal
import sys
import threading
import time

from pynput import keyboard

from agent.claude_agent import VisuAgent
from io.stt import escutar
from io.tts import falar
from agent.context import capturar_contexto

# ─── Configuração ────────────────────────────────────────────────────────────

HOTKEY_ATIVAR   = keyboard.Key.f9   # Pressione F9 para falar com o Visu
SEGUNDOS_AUDIO  = 5                 # Duração máxima da gravação

# ─── Estado global ───────────────────────────────────────────────────────────

agente   = VisuAgent()
ocupado  = threading.Event()

# ─── Loop principal ──────────────────────────────────────────────────────────

def ao_pressionar(tecla):
    if tecla != HOTKEY_ATIVAR:
        return
    if ocupado.is_set():
        return

    ocupado.set()
    threading.Thread(target=ciclo_agente, daemon=True).start()


def ciclo_agente():
    try:
        falar("Ouvindo...")

        # 1. Captura a voz do usuário
        texto = escutar(segundos=SEGUNDOS_AUDIO)
        if not texto:
            falar("Não entendi. Tente novamente.")
            return

        print(f"[Visu] Você disse: {texto}")

        # 2. Captura contexto atual da tela
        contexto = capturar_contexto()

        # 3. Envia para o agente Claude
        resposta, acoes = agente.processar(texto, contexto)

        # 4. Fala a resposta
        if resposta:
            falar(resposta)

    except Exception as e:
        print(f"[Visu] Erro: {e}")
        falar("Ocorreu um erro. Tente novamente.")
    finally:
        ocupado.clear()


def main():
    print("=" * 50)
    print("  Visu — Agente de Acessibilidade com IA")
    print(f"  Pressione F9 para falar com o Visu")
    print("=" * 50)

    # Inicia monitor de tela em background
    from agent.screen_monitor import obter_monitor
    monitor = obter_monitor()
    monitor.iniciar()

    falar("Visu iniciado. Pressione F9 para começar.")

    with keyboard.Listener(on_press=ao_pressionar) as listener:
        listener.join()


if __name__ == "__main__":
    signal.signal(signal.SIGINT, lambda s, f: sys.exit(0))
    main()
