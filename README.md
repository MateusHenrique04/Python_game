# Treino Python

Aplicativo desktop em **PySide6** para prática deliberada de Python com gamificação, repetição espaçada, rating Elo e modo Code Rush.

## Funcionalidades

- **120 exercícios verificados** distribuídos em 6 unidades (20 por unidade), do nível básico ao avançado.
- **4 tipos de exercício**:
  - `codigo` — implemente a função e valide contra testes reais.
  - `bug` — encontre e corrija o erro no código.
  - `saida` — preveja o que o código irá imprimir.
  - `multipla_escolha` — questões conceituais com atalhos de teclado (`1`–`4`).
- **Modos de treino**:
  - **Trilha do Currículo** (6 unidades progressivas com barra de progresso real).
  - **Modo Rated (Elo)** para acompanhar sua evolução.
  - **Code Rush** (3 minutos, máximo de 3 erros).
  - **Desafio Diário**.
  - **Revisão Espaçada** com prioridade automática.
- **Interface minimalista** com abas (`Início`, `Trilha`, `Estatísticas`), **temas claro e escuro** (contraste WCAG AA ≥ 4.5) e editor Python com numeração de linhas e realce de sintaxe.
- **Estatísticas e Conquistas** com precisão por tema, XP, níveis e sequência diária.

## Como executar pelo código-fonte

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Executável (.exe)

O executável `TreinoPython.exe` é gerado com **PyInstaller**:

```powershell
.\venv\Scripts\pyinstaller.exe --noconfirm --clean --onefile --windowed --name TreinoPython --add-data "dados\exemplo_exercicios.jsonl;dados" main.py
```

O arquivo gerado fica em `dist/TreinoPython.exe` e cria automaticamente a pasta `dados/treino_python.db` ao lado do executável para salvar seu progresso.

## Testes e Lint

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests
.\venv\Scripts\ruff.exe check treino_python tests main.py
```
