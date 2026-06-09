"""
stt.py — Speech-to-Text usando Whisper (OpenAI, roda local)
Grava o microfone por N segundos e transcreve em português.
"""

import tempfile
import os
import subprocess

try:
    import sounddevice as sd
    import soundfile as sf
    import whisper
    WHISPER_DISPONIVEL = True
except ImportError:
    WHISPER_DISPONIVEL = False

# Carrega o modelo uma vez (small é bom equilíbrio qualidade/velocidade)
_modelo_whisper = None

def _carregar_modelo():
    global _modelo_whisper
    if _modelo_whisper is None:
        print("[STT] Carregando modelo Whisper (small)...")
        _modelo_whisper = whisper.load_model("small")
        print("[STT] Modelo carregado.")
    return _modelo_whisper


def escutar(segundos: int = 5, taxa_amostragem: int = 16000) -> str:
    """
    Grava o microfone por `segundos` segundos e retorna o texto transcrito.
    Retorna string vazia se não conseguir transcrever.
    """
    if not WHISPER_DISPONIVEL:
        print("[STT] Whisper não instalado. Instale com: pip install openai-whisper sounddevice soundfile")
        return ""

    try:
        print(f"[STT] Gravando {segundos} segundos...")
        audio = sd.rec(
            int(segundos * taxa_amostragem),
            samplerate=taxa_amostragem,
            channels=1,
            dtype="float32"
        )
        sd.wait()

        # Salva temporariamente
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            caminho = f.name

        sf.write(caminho, audio, taxa_amostragem)

        # Transcreve
        modelo = _carregar_modelo()
        resultado = modelo.transcribe(caminho, language="pt", fp16=False)
        os.unlink(caminho)

        texto = resultado.get("text", "").strip()
        return texto

    except Exception as e:
        print(f"[STT] Erro ao gravar/transcrever: {e}")
        return ""
