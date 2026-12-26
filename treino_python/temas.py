"""Temas claro/escuro com pares de contraste verificáveis (WCAG AA >= 4.5)."""

TEMAS: dict[str, dict[str, str]] = {
    "claro": {
        "fundo": "#f4f6fa",
        "superficie": "#ffffff",
        "superficie_elevada": "#f8fafc",
        "superficie_alt": "#e9eef5",
        "borda": "#cbd5e1",
        "borda_suave": "#e2e8f0",
        "texto": "#0f172a",
        "texto_suave": "#475569",
        "primaria": "#1d4ed8",
        "primaria_hover": "#1e40af",
        "primaria_pressed": "#1e3a8a",
        "primaria_texto": "#ffffff",
        "verde": "#15803d",
        "verde_fundo": "#dcfce7",
        "vermelho": "#b91c1c",
        "vermelho_fundo": "#fee2e2",
        "amarelo": "#92400e",
        "amarelo_fundo": "#fef3c7",
        "acento_rated": "#1d4ed8",
        "acento_rated_fundo": "#dbeafe",
        "acento_rush": "#c2410c",
        "acento_rush_fundo": "#ffedd5",
        "acento_diario": "#6d28d9",
        "acento_diario_fundo": "#ede9fe",
        "acento_revisao": "#0f766e",
        "acento_revisao_fundo": "#ccfbf1",
        "editor_bg": "#f8fafc",
        "linha_ativa_bg": "#e8f0fe",
        "console_bg": "#f1f5f9",
        "keyword": "#1d4ed8",
        "string": "#15803d",
        "number": "#b45309",
        "comment": "#64748b",
        "builtin": "#7c3aed",
        "def_name": "#0369a1",
        "decorator": "#be185d",
        "gutter_bg": "#eef2f7",
        "gutter_fg": "#64748b",
        "gutter_ativa_fg": "#0f172a",
    },
    "escuro": {
        "fundo": "#0b1120",
        "superficie": "#131c31",
        "superficie_elevada": "#1b2640",
        "superficie_alt": "#24324f",
        "borda": "#334155",
        "borda_suave": "#1e293b",
        "texto": "#f8fafc",
        "texto_suave": "#cbd5e1",
        "primaria": "#3b82f6",
        "primaria_hover": "#60a5fa",
        "primaria_pressed": "#2563eb",
        "primaria_texto": "#0f172a",
        "verde": "#4ade80",
        "verde_fundo": "#14532d",
        "vermelho": "#fca5a5",
        "vermelho_fundo": "#450a0a",
        "amarelo": "#fbbf24",
        "amarelo_fundo": "#78350f",
        "acento_rated": "#60a5fa",
        "acento_rated_fundo": "#1e3a5f",
        "acento_rush": "#fb923c",
        "acento_rush_fundo": "#431407",
        "acento_diario": "#c4b5fd",
        "acento_diario_fundo": "#2e1065",
        "acento_revisao": "#2dd4bf",
        "acento_revisao_fundo": "#042f2e",
        "editor_bg": "#0f172a",
        "linha_ativa_bg": "#1e293b",
        "console_bg": "#090e1a",
        "keyword": "#60a5fa",
        "string": "#4ade80",
        "number": "#fbbf24",
        "comment": "#94a3b8",
        "builtin": "#c084fc",
        "def_name": "#38bdf8",
        "decorator": "#f472b6",
        "gutter_bg": "#0c1322",
        "gutter_fg": "#64748b",
        "gutter_ativa_fg": "#e2e8f0",
    },
}

PARES_LEGIVEIS: tuple[tuple[str, str], ...] = (
    ("texto", "fundo"),
    ("texto", "superficie"),
    ("texto_suave", "fundo"),
    ("texto_suave", "superficie"),
    ("primaria_texto", "primaria"),
    ("verde", "verde_fundo"),
    ("vermelho", "vermelho_fundo"),
    ("amarelo", "amarelo_fundo"),
    ("acento_rated", "acento_rated_fundo"),
    ("acento_rush", "acento_rush_fundo"),
    ("acento_diario", "acento_diario_fundo"),
    ("acento_revisao", "acento_revisao_fundo"),
)


def _luminancia_relativa(cor_hex: str) -> float:
    h = cor_hex.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def canal(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def contraste_wcag(cor_frente: str, cor_fundo: str) -> float:
    l1 = _luminancia_relativa(cor_frente)
    l2 = _luminancia_relativa(cor_fundo)
    claro, escuro = (l1, l2) if l1 >= l2 else (l2, l1)
    return (claro + 0.05) / (escuro + 0.05)


def paleta(nome_tema: str = "claro") -> dict[str, str]:
    return TEMAS.get(nome_tema, TEMAS["claro"])


def cores_editor(nome_tema: str) -> dict[str, str]:
    p = paleta(nome_tema)
    return {
        "keyword": p["keyword"],
        "string": p["string"],
        "number": p["number"],
        "comment": p["comment"],
        "builtin": p["builtin"],
        "def_name": p["def_name"],
        "decorator": p["decorator"],
        "editor_bg": p["editor_bg"],
        "linha_ativa_bg": p["linha_ativa_bg"],
        "borda": p["borda_suave"],
        "gutter_bg": p["gutter_bg"],
        "gutter_fg": p["gutter_fg"],
        "gutter_ativa_fg": p["gutter_ativa_fg"],
    }


def gerar_qss(nome_tema: str = "claro") -> str:
    p = paleta(nome_tema)
    return f"""
    QMainWindow, QWidget[pagina="true"] {{
        background-color: {p['fundo']};
        color: {p['texto']};
    }}
    QWidget {{
        color: {p['texto']};
        font-family: "Segoe UI", "Inter", sans-serif;
        font-size: 13px;
    }}
    QLabel {{
        background-color: transparent;
    }}
    QToolTip {{
        background-color: {p['superficie_elevada']};
        color: {p['texto']};
        border: 1px solid {p['borda']};
        border-radius: 6px;
        padding: 4px 8px;
        font-size: 12px;
    }}

    /* Cards & Surfaces */
    QFrame[card="true"] {{
        background-color: {p['superficie']};
        border: 1px solid {p['borda_suave']};
        border-radius: 12px;
    }}
    QFrame[card_modo="true"] {{
        background-color: {p['superficie']};
        border: 1px solid {p['borda_suave']};
        border-radius: 12px;
    }}
    QFrame[card_modo="true"]:hover {{
        background-color: {p['superficie_elevada']};
        border: 1px solid {p['primaria']};
    }}
    QFrame[kpi="true"] {{
        background-color: {p['superficie_elevada']};
        border: 1px solid {p['borda_suave']};
        border-radius: 10px;
    }}
    QFrame[banner="true"] {{
        background-color: {p['superficie_elevada']};
        border: 1px solid {p['borda_suave']};
        border-left: 4px solid {p['borda']};
        border-radius: 8px;
    }}
    QFrame[banner="true"][tom="verde"] {{
        background-color: {p['verde_fundo']};
        border-color: {p['verde']};
        border-left: 4px solid {p['verde']};
    }}
    QFrame[banner="true"][tom="vermelho"] {{
        background-color: {p['vermelho_fundo']};
        border-color: {p['vermelho']};
        border-left: 4px solid {p['vermelho']};
    }}
    QFrame[banner="true"][tom="amarelo"] {{
        background-color: {p['amarelo_fundo']};
        border-color: {p['amarelo']};
        border-left: 4px solid {p['amarelo']};
    }}
    QFrame[hud_rush="true"] {{
        background-color: {p['acento_rush_fundo']};
        border: 1px solid {p['acento_rush']};
        border-radius: 10px;
    }}
    QFrame[hud_rush="true"][urgente="true"] {{
        background-color: {p['vermelho_fundo']};
        border: 1px solid {p['vermelho']};
    }}

    /* Typography */
    QLabel[titulo="true"] {{
        font-size: 22px;
        font-weight: 700;
        color: {p['texto']};
    }}
    QLabel[titulo_secao="true"] {{
        font-size: 13px;
        font-weight: 700;
        color: {p['texto_suave']};
        letter-spacing: 0.4px;
    }}
    QLabel[enunciado="true"] {{
        font-size: 17px;
        font-weight: 600;
        color: {p['texto']};
    }}
    QLabel[unidade_titulo="true"] {{
        font-size: 15px;
        font-weight: 700;
        color: {p['texto']};
    }}
    QLabel[subtitulo="true"] {{
        color: {p['texto_suave']};
        font-size: 12px;
    }}
    QLabel[mono_grande="true"] {{
        font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace;
        font-size: 24px;
        font-weight: 700;
    }}
    QLabel[kpi_valor="true"] {{
        font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace;
        font-size: 20px;
        font-weight: 700;
        color: {p['texto']};
    }}
    QLabel[kpi_rotulo="true"] {{
        font-size: 11px;
        font-weight: 600;
        color: {p['texto_suave']};
    }}
    QLabel[num_unidade="true"] {{
        background-color: {p['superficie_alt']};
        color: {p['texto']};
        border-radius: 17px;
        font-size: 14px;
        font-weight: 700;
    }}
    QLabel[num_unidade="true"][estado="concluida"] {{
        background-color: {p['verde_fundo']};
        color: {p['verde']};
        border: 1px solid {p['verde']};
    }}
    QLabel[num_unidade="true"][estado="andamento"] {{
        background-color: {p['acento_rated_fundo']};
        color: {p['acento_rated']};
        border: 1px solid {p['acento_rated']};
    }}

    /* Badges & Chips */
    QLabel[badge="true"] {{
        background-color: {p['superficie_elevada']};
        color: {p['texto']};
        border: 1px solid {p['borda']};
        border-radius: 9px;
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 600;
    }}
    QLabel[badge="true"][tom="verde"] {{
        background-color: {p['verde_fundo']};
        color: {p['verde']};
        border-color: {p['verde']};
    }}
    QLabel[badge="true"][tom="vermelho"] {{
        background-color: {p['vermelho_fundo']};
        color: {p['vermelho']};
        border-color: {p['vermelho']};
    }}
    QLabel[badge="true"][tom="amarelo"] {{
        background-color: {p['amarelo_fundo']};
        color: {p['amarelo']};
        border-color: {p['amarelo']};
    }}
    QLabel[badge="true"][tom="rated"] {{
        background-color: {p['acento_rated_fundo']};
        color: {p['acento_rated']};
        border-color: {p['acento_rated']};
    }}
    QLabel[badge="true"][tom="rush"] {{
        background-color: {p['acento_rush_fundo']};
        color: {p['acento_rush']};
        border-color: {p['acento_rush']};
    }}
    QLabel[badge="true"][tom="diario"] {{
        background-color: {p['acento_diario_fundo']};
        color: {p['acento_diario']};
        border-color: {p['acento_diario']};
    }}
    QLabel[badge="true"][tom="revisao"] {{
        background-color: {p['acento_revisao_fundo']};
        color: {p['acento_revisao']};
        border-color: {p['acento_revisao']};
    }}
    QLabel[chip="true"] {{
        background-color: {p['superficie_alt']};
        color: {p['texto_suave']};
        border: none;
        border-radius: 6px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 600;
    }}

    /* Buttons */
    QPushButton {{
        background-color: {p['superficie_elevada']};
        color: {p['texto']};
        border: 1px solid {p['borda']};
        border-radius: 8px;
        padding: 8px 14px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {p['superficie_alt']};
        border-color: {p['texto_suave']};
    }}
    QPushButton:pressed {{
        background-color: {p['borda_suave']};
    }}
    QPushButton:focus {{
        border: 1px solid {p['primaria']};
    }}
    QPushButton:disabled {{
        color: {p['texto_suave']};
        background-color: {p['superficie_alt']};
        border-color: {p['borda_suave']};
    }}
    QPushButton[primario="true"] {{
        background-color: {p['primaria']};
        color: {p['primaria_texto']};
        border: 1px solid {p['primaria']};
    }}
    QPushButton[primario="true"]:hover {{
        background-color: {p['primaria_hover']};
        border-color: {p['primaria_hover']};
    }}
    QPushButton[primario="true"]:pressed {{
        background-color: {p['primaria_pressed']};
        border-color: {p['primaria_pressed']};
    }}
    QPushButton[primario="true"]:disabled {{
        background-color: {p['superficie_alt']};
        color: {p['texto_suave']};
        border-color: {p['borda']};
    }}
    QPushButton[fantasma="true"] {{
        background-color: transparent;
        border: 1px solid transparent;
        color: {p['texto_suave']};
    }}
    QPushButton[fantasma="true"]:hover {{
        background-color: {p['superficie_alt']};
        color: {p['texto']};
    }}
    QPushButton[nav_tab="true"] {{
        background-color: transparent;
        color: {p['texto_suave']};
        border: none;
        border-bottom: 2px solid transparent;
        border-radius: 0px;
        padding: 8px 14px;
        font-weight: 600;
    }}
    QPushButton[nav_tab="true"]:hover {{
        color: {p['texto']};
        background-color: transparent;
    }}
    QPushButton[nav_tab="true"][ativo="true"] {{
        color: {p['primaria']};
        border-bottom: 2px solid {p['primaria']};
        background-color: transparent;
    }}
    QPushButton[modo_compacto="true"] {{
        background-color: {p['superficie']};
        color: {p['texto']};
        border: 1px solid {p['borda_suave']};
        border-radius: 10px;
        padding: 12px 14px;
        font-weight: 600;
        text-align: center;
    }}
    QPushButton[modo_compacto="true"]:hover {{
        background-color: {p['superficie_elevada']};
        border-color: {p['primaria']};
    }}
    QPushButton[modo_compacto="true"]:disabled {{
        color: {p['texto_suave']};
        background-color: {p['superficie_elevada']};
        border-color: {p['borda_suave']};
    }}
    QPushButton[opcao="true"] {{
        background-color: {p['superficie_elevada']};
        color: {p['texto']};
        border: 1px solid {p['borda']};
        border-radius: 10px;
        padding: 12px 16px;
        text-align: left;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton[opcao="true"]:hover {{
        background-color: {p['superficie_alt']};
        border-color: {p['primaria']};
    }}
    QPushButton[opcao="true"][estado="selecionada"] {{
        background-color: {p['acento_rated_fundo']};
        color: {p['acento_rated']};
        border: 2px solid {p['primaria']};
    }}
    QPushButton[opcao="true"][estado="correta"] {{
        background-color: {p['verde_fundo']};
        color: {p['verde']};
        border: 2px solid {p['verde']};
    }}
    QPushButton[opcao="true"][estado="errada"] {{
        background-color: {p['vermelho_fundo']};
        color: {p['vermelho']};
        border: 2px solid {p['vermelho']};
    }}

    /* Inputs & Editor */
    QLineEdit {{
        background-color: {p['editor_bg']};
        color: {p['texto']};
        border: 1px solid {p['borda']};
        border-radius: 8px;
        padding: 9px 12px;
        font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace;
        font-size: 13px;
    }}
    QLineEdit:focus {{
        border: 1.5px solid {p['primaria']};
    }}
    QPlainTextEdit, QTextEdit {{
        background-color: {p['editor_bg']};
        color: {p['texto']};
        border: 1px solid {p['borda_suave']};
        border-radius: 10px;
        padding: 6px;
    }}
    QPlainTextEdit:focus, QTextEdit:focus {{
        border: 1px solid {p['primaria']};
    }}
    QPlainTextEdit[console="true"] {{
        background-color: {p['console_bg']};
        border: 1px solid {p['borda_suave']};
        border-radius: 8px;
        font-family: "Cascadia Code", "JetBrains Mono", "Consolas", monospace;
        font-size: 12px;
        padding: 8px;
    }}

    /* Progress bars */
    QProgressBar {{
        background-color: {p['superficie_alt']};
        border: none;
        border-radius: 5px;
        height: 8px;
        text-align: center;
    }}
    QProgressBar::chunk {{
        background-color: {p['primaria']};
        border-radius: 5px;
    }}
    QProgressBar[tom="verde"]::chunk {{
        background-color: {p['verde']};
    }}
    QProgressBar[tom="amarelo"]::chunk {{
        background-color: {p['amarelo']};
    }}
    QProgressBar[tom="vermelho"]::chunk {{
        background-color: {p['vermelho']};
    }}
    QProgressBar[fino="true"] {{
        height: 5px;
        border-radius: 2px;
    }}

    /* ScrollArea & ScrollBars */
    QScrollArea {{
        background-color: transparent;
        border: none;
    }}
    QScrollArea > QWidget > QWidget {{
        background-color: transparent;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px 0;
    }}
    QScrollBar::handle:vertical {{
        background: {p['borda']};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {p['texto_suave']};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: transparent;
        height: 0px;
    }}
    QScrollBar:horizontal {{
        background: transparent;
        height: 8px;
        margin: 0 2px;
    }}
    QScrollBar::handle:horizontal {{
        background: {p['borda']};
        border-radius: 4px;
        min-width: 24px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
        background: transparent;
        width: 0px;
    }}

    /* Splitter */
    QSplitter::handle {{
        background-color: transparent;
        width: 8px;
        height: 8px;
    }}
    QSplitter::handle:hover {{
        background-color: {p['borda']};
        border-radius: 4px;
    }}
    """
