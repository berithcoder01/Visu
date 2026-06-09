"""
tts.py — Text-to-Speech usando Piper
Converte texto em voz e reproduz via aplay/pipewire.
"""

import subprocess
import tempfile
import os
import yaml
from pathlib import Path

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"

def carregar_config_tts():
    try:
        with open(CONFIG_PATH) as f:
            cfg = yaml.safe_load(f)
        return cfg.get("piper", {})
    except Exception:
        return {}


def falar(texto: str):
    """
    Converte texto em voz usando Piper e reproduz o áudio.
    """
    if not texto or not texto.strip():
        return

    cfg = carregar_config_tts()
    piper_bin   = cfg.get("executavel", "piper")
    modelo_path = cfg.get("modelo", "")
    player      = cfg.get("player", "aplay")  # ou "paplay", "pw-play"

    if not modelo_path:
        print(f"[TTS] AVISO: caminho do modelo Piper não configurado em config.yaml")
        print(f"[TTS] Texto que seria falado: {texto}")
        return

    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            caminho_wav = f.name

        # Piper: lê texto do stdin, grava WAV no arquivo
        proc = subprocess.run(
            [piper_bin, "--model", modelo_path, "--output_file", caminho_wav],
            input=texto.encode("utf-8"),
            capture_output=True,
            timeout=15
        )

        if proc.returncode != 0:
            print(f"[TTS] Erro Piper: {proc.stderr.decode()}")
            return

        # Reproduz o áudio
        subprocess.run(
            [player, caminho_wav],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=60
        )

    except FileNotFoundError:
        print(f"[TTS] Piper não encontrado em '{piper_bin}'. Verifique config.yaml")
        print(f"[TTS] Texto: {texto}")
    except Exception as e:
        print(f"[TTS] Erro: {e}")
        print(f"[TTS] Texto: {texto}")
    finally:
        try:
            os.unlink(caminho_wav)
        except Exception:
            pass
