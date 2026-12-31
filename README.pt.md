<div align="center">

<img src="logo.png" alt="Logo do Pomodoro Inteligente" width="160">

# Pomodoro Inteligente

**Um timer Pomodoro que espera você parar de verdade.**<br>
Ele detecta atividade real de mouse e teclado e só te interrompe para o descanso quando você realmente parou de trabalhar.

[![CI](https://github.com/obrenoalvim/smartPomodoro/actions/workflows/ci.yml/badge.svg)](https://github.com/obrenoalvim/smartPomodoro/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Plataforma](https://img.shields.io/badge/Plataforma-Windows%20%7C%20Linux-lightgrey)](#instalação)
[![GitHub stars](https://img.shields.io/github/stars/obrenoalvim/smartPomodoro?style=flat&logo=github&color=e5484d)](https://github.com/obrenoalvim/smartPomodoro/stargazers)

[English](README.md) · **Português**

[Como funciona](#como-funciona) · [Instalação](#instalação) · [Uso](#uso) · [Configurações](#configurações) · [Perguntas frequentes](#perguntas-frequentes)

<img src=".github/social-preview.png" alt="smartPomodoro: A Pomodoro that knows when you are working." width="860">

</div>

---

A maioria dos apps Pomodoro interrompe você exatamente quando o timer termina. O Pomodoro Inteligente espera você parar de verdade, e converte o tempo extra que você trabalhou em um descanso maior.

## Como funciona

1. O timer de foco de 25 minutos inicia normalmente.
2. Ao zerar, o app detecta se você ainda está ativo.
3. Se estiver ativo, entra no modo **Extensão**, e o tempo extra acumula.
4. Depois de `N` segundos sem input, aparece a notificação de descanso.
5. O descanso é a duração base mais um bônus proporcional ao tempo extra.

## Instalação

### Windows

```bash
pip install pynput pystray Pillow
```

```bash
pythonw pomodoro_windows.py
```

### Linux / Ubuntu

```bash
pip install pynput pystray Pillow
sudo apt install python3-tk
python3 pomodoro_linux.py
```

> **Permissões do pynput (se não funcionar):**
> ```bash
> sudo usermod -aG input $USER  # faça logout e login depois
> ```

## Uso

- O app abre a janela e um ícone na bandeja do sistema
- Clique no ícone da bandeja para mostrar ou esconder a janela
- Fechar a janela encerra o app
- Clique em **⚙** para abrir/fechar as configurações
- O ícone da bandeja muda de cor conforme o estado:
  - 🔵 Foco
  - 🟠 Extensão
  - 🟢 Descanso
  - ⚫ Pausado

## Configurações

| Parâmetro | Padrão | Descrição |
|-----------|--------|-----------|
| `foco_minutos` | `25` | Duração do foco em minutos |
| `descanso_base_minutos` | `5` | Descanso base em minutos |
| `inatividade_segundos` | `8` | Segundos sem input para disparar o descanso |
| `fator_bonus` | `0.25` | Multiplicador do tempo extra no descanso |
| `som_ativado` | `true` | Ativar/desativar o som de notificação |

**Configurações salvas em:**
- Windows: `%APPDATA%\PomodoroInteligente\config.json`
- Linux: `~/.config/pomodoro_inteligente/config.json`

## Teste rápido

Para validar o fluxo completo sem esperar 25 minutos:

1. Abra o app
2. Clique em ⚙ e defina **Foco (min)** como `0.1` (6 segundos)
3. Defina **Inatividade (s)** como `3`
4. Clique fora para salvar
5. Clique em **Resetar**
6. Aguarde 6 segundos e o timer zera
7. Mova o mouse para entrar no modo **Extensão** (ícone laranja)
8. Pare por 3 segundos e a janela de descanso aparece
9. Clique em **Começar descanso** e o timer de descanso inicia
10. Aguarde o descanso terminar e ele volta ao foco

---

## Perguntas frequentes

**Ele registra o que eu digito?**
Não. Os listeners de mouse e teclado só atualizam o horário da última atividade. O app nunca grava quais teclas você aperta nem onde você clica.

**Por que o timer não para no zero?**
Esse é o ponto. No zero o app confere se você ainda está trabalhando. Se estiver, entra no modo Extensão e conta o tempo extra para um descanso maior.

**Quais sistemas suporta?**
Windows e Linux, cada um com seu próprio script (`pomodoro_windows.py` e `pomodoro_linux.py`).

**Onde fica a minha configuração?**
Em `%APPDATA%\PomodoroInteligente\config.json` no Windows e `~/.config/pomodoro_inteligente/config.json` no Linux.

## Mais ferramentas desktop do mesmo autor

- [**claude-usage-tray**](https://github.com/obrenoalvim/claude-usage-tray): ícone na bandeja do Windows com o uso de 5 horas do Claude Code.
- [**win-mute**](https://github.com/obrenoalvim/win-mute): toolkit PowerShell que desliga a IA do Windows, telemetria e bloatware.
- [**rigdeck**](https://github.com/obrenoalvim/rigdeck): um Stream Deck sem hardware, controlado pelo celular.

## Contribuindo

Leia o [CONTRIBUTING.md](CONTRIBUTING.md) para os guias de contribuição. Veja também o [changelog](CHANGELOG.md).

## Licença

MIT, veja [LICENSE](LICENSE).

---

<div align="center">

Se o Pomodoro Inteligente parou de interromper o seu fluxo, uma ⭐ ajuda outras pessoas a encontrá-lo.

<sub>**Tópicos:** pomodoro · pomodoro-timer · focus-timer · productivity · idle-detection · activity-detection · system-tray · pynput · pystray · python · windows · linux</sub>

</div>
