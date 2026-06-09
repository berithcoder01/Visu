# Visu — Agente de Acessibilidade com IA para Linux

Agente de acessibilidade conversacional para Ubuntu/GNOME que usa Claude (Anthropic) para entender comandos de voz, ler o contexto da tela e executar ações no sistema.

## O que o Visu faz

- Ouve seu comando de voz (pressione F9)
- Captura o contexto da tela (janela ativa, posição do mouse, elemento sob o cursor)
- Entende a intenção via Claude (IA)
- Executa ações: abre apps, navega, clica, digita
- Responde com voz via Piper

**Exemplo de uso:**
> "Abre o Cursor pra mim"
> → Visu abre o editor Cursor
> → Visu fala: "O Cursor está aberto. Quer que eu abra algum projeto?"

---

## Pré-requisitos do sistema

```bash
# Ferramentas essenciais
sudo apt install -y \
  xdotool \
  wmctrl \
  scrot \
  python3-pip \
  python3-pyatspi \
  portaudio19-dev \
  ffmpeg
```

---

## Instalação

### 1. Clone ou copie o projeto

```bash
cp -r visu/ ~/visu
cd ~/visu
```

### 2. Crie um ambiente virtual Python

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instale as dependências Python

```bash
pip install -r requirements.txt
```

> **Nota:** A instalação do Whisper pode demorar alguns minutos pois baixa o modelo.

### 4. Configure o Piper TTS

Se ainda não instalou o Piper:

```bash
# Baixa o executável do Piper
wget https://github.com/rhasspy/piper/releases/latest/download/piper_linux_x86_64.tar.gz
tar -xzf piper_linux_x86_64.tar.gz
sudo mv piper/piper /usr/local/bin/piper

# Baixa um modelo de voz em PT-BR
mkdir -p ~/.local/share/piper
wget -O ~/.local/share/piper/pt_BR-faber-medium.onnx \
  https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx
wget -O ~/.local/share/piper/pt_BR-faber-medium.onnx.json \
  https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx.json
```

### 5. Configure o config.yaml

```bash
nano ~/visu/config.yaml
```

Edite os campos:
- `claude_api_key`: sua chave da API do Claude (https://console.anthropic.com/)
- `piper.executavel`: caminho do executável piper
- `piper.modelo`: caminho do arquivo .onnx do modelo de voz

---

## Uso

```bash
cd ~/visu
source .venv/bin/activate
python main.py
```

Pressione **F9** para ativar o Visu e fale seu comando.

### Exemplos de comandos

| Você fala | Visu faz |
|---|---|
| "Abre o terminal" | Abre o GNOME Terminal |
| "Onde está o mouse?" | Fala a posição e o elemento sob o cursor |
| "Quais janelas estão abertas?" | Lista todas as janelas |
| "Vai para a janela do Firefox" | Coloca o Firefox em foco |
| "Abre o GitHub no navegador" | Abre github.com |
| "Clica aqui" | Clica na posição atual do mouse |
| "Digita olá mundo" | Digita o texto na janela ativa |
| "Salva o arquivo" | Pressiona Ctrl+S |
| "Fecha essa janela" | Fecha a janela ativa |

---

## Iniciar automaticamente com o sistema

Para o Visu iniciar junto com o Ubuntu:

```bash
# Cria um script de inicialização
cat > ~/.local/share/applications/visu-autostart.desktop << EOF
[Desktop Entry]
Type=Application
Name=Visu
Exec=/bin/bash -c "cd ~/visu && source .venv/bin/activate && python main.py"
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
EOF

cp ~/.local/share/applications/visu-autostart.desktop ~/.config/autostart/
```

---

## Estrutura do projeto

```
visu/
├── main.py              # Ponto de entrada, loop de hotkeys
├── config.yaml          # Configurações (API key, Piper, Whisper)
├── requirements.txt     # Dependências Python
├── agent/
│   ├── claude_agent.py  # Integração Claude API + tool use
│   └── context.py       # Captura de tela, mouse, AT-SPI
├── io/
│   ├── stt.py           # Entrada de voz (Whisper)
│   └── tts.py           # Saída de voz (Piper)
└── actions/
    └── tools.py         # Ferramentas do sistema (xdotool, wmctrl)
```

---

## Solução de problemas

**"Piper não encontrado"**
Verifique o caminho em `config.yaml > piper.executavel`

**"Whisper não instalado"**
```bash
pip install openai-whisper sounddevice soundfile
```

**"xdotool não encontrado"**
```bash
sudo apt install xdotool wmctrl scrot
```

**Microfone não detectado**
```bash
# Verifica dispositivos disponíveis
python3 -c "import sounddevice; print(sounddevice.query_devices())"
```

**AT-SPI não funciona**
```bash
sudo apt install python3-pyatspi at-spi2-core
# Reinicie a sessão GNOME após instalar
```
