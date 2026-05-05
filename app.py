import os
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Sales Copilot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# === CSS ===================================================================
# Note: .stButton > button selectors work ONLY if applied broadly (no scoped
# wrappers — Streamlit ignores parent divs injected via st.markdown).
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@400;700&family=Kalam:wght@300;400;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* Fonts */
html, body, p, div, span, label, input, textarea, button,
[class*="css"], [class*="st-"] {
    font-family: 'Kalam', cursive !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none !important; }

/* Sidebar border */
section[data-testid="stSidebar"] {
    border-right: 2px solid #2a2a2a !important;
}

/* ALL buttons: light pill */
.stButton > button,
.stDownloadButton > button {
    font-family: 'Kalam', cursive !important;
    font-size: 14px !important;
    font-weight: 400 !important;
    background-color: #fafaf6 !important;
    color: #1a1a1a !important;
    border: 1.8px solid #2a2a2a !important;
    border-radius: 999px !important;
    box-shadow: 2px 2px 0 rgba(42,42,42,0.20) !important;
    padding: 6px 16px !important;
    line-height: 1.4 !important;
    transition: background .1s !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #ffe45c !important;
    color: #1a1a1a !important;
    border-color: #2a2a2a !important;
}
.stButton > button:focus, .stDownloadButton > button:focus {
    box-shadow: 0 0 0 3px rgba(255,228,92,.5) !important;
}

/* Bottom chat-input container */
.stBottomBlockContainer {
    background-color: #f2f0e8 !important;
    border-top: 2px solid #2a2a2a !important;
    padding-top: 10px !important;
}
[data-testid="stBottom"],
[data-testid="stChatInputContainer"] {
    background-color: #f2f0e8 !important;
}

/* Chat input textarea */
[data-testid="stChatInput"] textarea {
    font-family: 'Kalam', cursive !important;
    font-size: 15px !important;
    border: 2px solid #2a2a2a !important;
    border-radius: 12px !important;
    background-color: #fafaf6 !important;
    color: #1a1a1a !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #8a8a8a !important; }

/* Chat message rows */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
}

/* Tabs */
[data-testid="stTabs"] [role="tab"] {
    font-family: 'Kalam', cursive !important;
    font-size: 14px !important;
    border-radius: 8px 8px 0 0 !important;
    border: 1.5px solid #b8b6ac !important;
    border-bottom: none !important;
    box-shadow: none !important;
    background: #f2f0e8 !important;
    color: #4a4a4a !important;
    padding: 6px 18px !important;
    margin-right: 4px !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: #fafaf6 !important;
    color: #1a1a1a !important;
    border-color: #2a2a2a !important;
    font-weight: 700 !important;
}
[data-testid="stTabs"] [role="tab"]:hover {
    background: #ffe45c !important;
    color: #1a1a1a !important;
}

/* Expander header */
details > summary p,
details > summary {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    text-transform: uppercase !important;
    letter-spacing: .07em !important;
    color: #8a8a8a !important;
}

/* Code */
code, pre { font-family: 'JetBrains Mono', monospace !important; }
</style>
""", unsafe_allow_html=True)

# === Session state ==========================================================
for k, v in [("messages", []), ("history", []), ("segments", [])]:
    if k not in st.session_state:
        st.session_state[k] = v

# === API key gate ===========================================================
api_key = os.environ.get("GROQ_API_KEY") or st.session_state.get("groq_key", "")

if not api_key:
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("""
        <div style="text-align:center;padding:70px 0 32px;">
          <div style="font-size:64px;line-height:1;margin-bottom:10px;">⚡</div>
          <h1 style="font-family:'Caveat',cursive;font-size:52px;margin:0 0 6px;font-weight:700;color:#1a1a1a;">
            Sales Copilot
          </h1>
          <p style="font-family:'Kalam',cursive;color:#4a4a4a;font-size:16px;line-height:1.5;margin-bottom:32px;">
            Assistant IA pour tes données commerciales Olist.<br>
            Compte gratuit sur <strong>console.groq.com</strong> pour obtenir ta clé.
          </p>
        </div>""", unsafe_allow_html=True)
        key_input = st.text_input("Clé API Groq", type="password", placeholder="gsk_…")
        if st.button("Démarrer →", use_container_width=True) and key_input.strip():
            st.session_state.groq_key = key_input.strip()
            st.rerun()
    st.stop()

# === Imports after auth =====================================================
from db import run_query, get_connection    # noqa: E402
from llm import generate_sql, format_answer # noqa: E402
from charts import auto_chart               # noqa: E402

get_connection()  # warm-up (cached by @st.cache_resource)

# === Data ===================================================================
CATEGORIES = [
    ("◉", "Leads chauds",        "Top 20 clients avec le plus fort potentiel de rachat : panier élevé + inactifs depuis 3 mois ?"),
    ("↺", "Churn / réactivation","Quels clients n'ont pas commandé depuis 6 mois, triés par valeur passée ?"),
    ("★", "Top vendeurs",        "Top 15 vendeurs par chiffre d'affaires avec leur note moyenne ?"),
    ("⚠", "Annulations",         "Quels vendeurs ont le plus de commandes annulées avec leur taux d'annulation ?"),
    ("▤", "Catégories produit",  "Chiffre d'affaires par catégorie produit (en anglais), du plus au moins élevé ?"),
    ("⌖", "Géographie",          "Top 10 états brésiliens par chiffre d'affaires total ?"),
]
SUGGESTIONS = [
    "Top 20 paniers SP",
    "Clients inactifs 6 mois",
    "Vendeurs notes < 3",
    "Avis 1 étoile récents",
    "GMV par mois",
]

# === Sidebar ================================================================
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Caveat',cursive;font-size:28px;font-weight:700;
                display:flex;align-items:center;gap:10px;
                margin-bottom:18px;padding-bottom:14px;border-bottom:1.5px dashed #b8b6ac;">
      <span style="width:20px;height:20px;background:#ffe45c;border:2px solid #2a2a2a;
                   border-radius:50%;flex-shrink:0;display:inline-block;"></span>
      Copilot
    </div>""", unsafe_allow_html=True)

    if st.button("＋  Nouvelle conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("""<div style="font-family:'JetBrains Mono',monospace;font-size:10px;
                    text-transform:uppercase;letter-spacing:.1em;color:#8a8a8a;
                    margin:18px 0 7px;">Catégories</div>""", unsafe_allow_html=True)
    for ico, label, query in CATEGORIES:
        if st.button(f"{ico}  {label}", key=f"cat_{label}", use_container_width=True):
            st.session_state.pending_query = query
            st.rerun()

    if st.session_state.history:
        st.markdown("""<div style="font-family:'JetBrains Mono',monospace;font-size:10px;
                        text-transform:uppercase;letter-spacing:.1em;color:#8a8a8a;
                        margin:18px 0 7px;">Récents</div>""", unsafe_allow_html=True)
        for i, h in enumerate(reversed(st.session_state.history[-6:])):
            short = h[:44] + "…" if len(h) > 44 else h
            if st.button(short, key=f"hist_{i}", use_container_width=True):
                st.session_state.pending_query = h
                st.rerun()

    if st.session_state.segments:
        st.markdown("""<div style="font-family:'JetBrains Mono',monospace;font-size:10px;
                        text-transform:uppercase;letter-spacing:.1em;color:#8a8a8a;
                        margin:18px 0 7px;">Segments sauvegardés</div>""", unsafe_allow_html=True)
        for seg in st.session_state.segments[-5:]:
            st.markdown(
                f'<div style="font-size:13px;color:#4a4a4a;padding:3px 8px;line-height:1.6;">'
                f'⊕ {seg["name"]} &nbsp;·&nbsp; {seg["rows"]:,} lignes</div>',
                unsafe_allow_html=True,
            )

    st.markdown("""
    <div style="margin-top:32px;padding-top:14px;border-top:1.5px dashed #b8b6ac;
                font-family:'JetBrains Mono',monospace;font-size:10px;
                color:#8a8a8a;line-height:2;">
      <div>Olist · 99 441 commandes</div>
      <div>2016 → 2018 · R$ 16M GMV</div>
      <div>Groq · llama-3.3-70b</div>
    </div>""", unsafe_allow_html=True)

# === Render AI result =======================================================
def render_result(msg: dict, key: str) -> None:
    answer = msg.get("content", "")
    sql    = msg.get("sql", "")
    df_csv = msg.get("df_csv")
    rows   = msg.get("row_count", 0)
    error  = msg.get("error")

    if error:
        st.markdown(
            f'<div style="border:2px solid #d97a6c;border-radius:10px;background:#fff5f3;'
            f'padding:14px;font-family:JetBrains Mono,monospace;font-size:12px;color:#c0392b;">'
            f"⚠ Erreur SQL — {error}</div>",
            unsafe_allow_html=True,
        )
        if sql:
            with st.expander("SQL généré"):
                st.code(sql, language="sql")
        return

    # Badge + NL answer
    st.markdown(
        '<p><span style="background:#ffe45c;border:1.8px solid #2a2a2a;border-radius:999px;'
        'padding:3px 12px;font-family:Kalam,cursive;font-size:12px;font-weight:700;'
        'letter-spacing:.04em;">AI</span></p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div style="font-family:Kalam,cursive;font-size:16px;line-height:1.6;'
        f'color:#1a1a1a;margin:4px 0 12px;">{answer}</div>',
        unsafe_allow_html=True,
    )

    if not df_csv:
        return

    df = pd.read_csv(pd.io.common.StringIO(df_csv))

    # Meta
    st.markdown(
        f'<div style="font-family:JetBrains Mono,monospace;font-size:11px;color:#8a8a8a;'
        f'text-transform:uppercase;letter-spacing:.08em;margin-bottom:10px;">'
        f"{rows:,} résultats &nbsp;·&nbsp; {df.shape[1]} colonnes</div>",
        unsafe_allow_html=True,
    )

    # Result card
    tab_data, tab_chart = st.tabs(["  Tableau  ", "  Graphique  "])
    with tab_data:
        st.dataframe(df.head(100), use_container_width=True, hide_index=True)
    with tab_chart:
        fig = auto_chart(df)
        if fig:
            st.plotly_chart(fig, use_container_width=True, key=f"chart_{key}")
        else:
            st.markdown(
                '<div style="text-align:center;color:#8a8a8a;'
                'font-family:JetBrains Mono,monospace;font-size:11px;padding:32px 0;">'
                'Pas de visualisation disponible pour ce résultat</div>',
                unsafe_allow_html=True,
            )

    # SQL toggle
    with st.expander("SQL généré"):
        st.code(sql, language="sql")

    # Actions
    c1, c2, c3, _ = st.columns([1.3, 1.5, 1.0, 3])
    with c1:
        st.download_button("⤓ Export CSV", df_csv, "leads.csv", "text/csv", key=f"dl_{key}")
    with c2:
        if st.button("⊕ Sauver segment", key=f"seg_{key}"):
            st.session_state.segments.append({"name": msg.get("query", "")[:30], "rows": rows})
            st.toast("✓ Segment sauvegardé !")
    with c3:
        if st.button("⤴ Partager", key=f"share_{key}"):
            st.toast("Lien copié !")


# === Welcome screen =========================================================
if not st.session_state.messages:
    st.markdown("""
    <div style="max-width:700px;margin:44px auto 6px;text-align:center;">
      <h1 style="font-family:'Caveat',cursive;font-size:58px;font-weight:700;
                 margin:0 0 10px;line-height:1;color:#1a1a1a;">
        Sales
        <span style="background:#ffe45c;padding:2px 12px;
                     transform:rotate(-1.2deg);display:inline-block;">Copilot</span>
      </h1>
      <p style="font-family:'Kalam',cursive;font-size:17px;color:#4a4a4a;
                line-height:1.6;margin:0 0 36px;">
        Pose une question en français ou en anglais — je génère le SQL,<br>
        exécute la requête et te donne une réponse claire avec les données.
      </p>
    </div>""", unsafe_allow_html=True)

    examples = [
        ("◉", "Leads chauds SP",  "Top 20 clients SP par panier moyen ?"),
        ("↺", "Réactivation",     "Clients sans commande depuis 6 mois triés par valeur passée ?"),
        ("★", "Top catégories",   "Chiffre d'affaires par catégorie produit en anglais ?"),
        ("▤", "Avis négatifs",    "Produits avec le plus d'avis 1 étoile ?"),
    ]
    cols = st.columns(4, gap="medium")
    for col, (ico, title, query) in zip(cols, examples):
        with col:
            # Card as styled markdown + button below
            st.markdown(
                f'<div style="border:2px solid #2a2a2a;border-radius:12px;background:#fafaf6;'
                f'padding:14px 14px 6px;box-shadow:3px 3px 0 #2a2a2a;margin-bottom:8px;'
                f'min-height:80px;">'
                f'<div style="font-family:Caveat,cursive;font-size:20px;font-weight:700;'
                f'margin-bottom:4px;">{ico} {title}</div>'
                f'<div style="font-family:Kalam,cursive;font-size:13px;color:#4a4a4a;'
                f'line-height:1.4;">{query}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if st.button("Lancer →", key=f"ex_{title}", use_container_width=True):
                st.session_state.pending_query = query
                st.rerun()
    st.markdown("<br>", unsafe_allow_html=True)

# === Chat history ===========================================================
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"], avatar="⚡" if msg["role"] == "assistant" else None):
        if msg["role"] == "user":
            st.markdown(
                f'<div style="font-family:Kalam,cursive;font-size:15px;color:#1a1a1a;">'
                f'{msg["content"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            render_result(msg, key=str(i))

# === Process new query ======================================================
user_input = st.chat_input("Pose ta question — ex. « Top 10 vendeurs en retard cette semaine »")
if not user_input and "pending_query" in st.session_state:
    user_input = st.session_state.pop("pending_query")

if user_input:
    user_input = user_input.strip()
    st.session_state.history.append(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(
            f'<div style="font-family:Kalam,cursive;font-size:15px;color:#1a1a1a;">'
            f'{user_input}</div>',
            unsafe_allow_html=True,
        )

    with st.chat_message("assistant", avatar="⚡"):
        with st.spinner("Analyse en cours…"):
            sql = error = df_csv = answer = ""
            row_count = 0
            try:
                sql = generate_sql(user_input, api_key)
                df, error = run_query(sql)
                if not error and df is not None:
                    row_count = len(df)
                    answer = format_answer(user_input, sql, df, api_key)
                    df_csv = df.to_csv(index=False)
            except Exception as e:
                error = str(e)

        ai_msg: dict = {
            "role": "assistant",
            "content": answer,
            "sql": sql,
            "df_csv": df_csv or None,
            "row_count": row_count,
            "query": user_input,
            "error": error or None,
        }
        render_result(ai_msg, key=f"new_{len(st.session_state.messages)}")

    st.session_state.messages.append(ai_msg)

# === Suggestion chips (active conversation only) ============================
if st.session_state.messages:
    st.markdown(
        '<div style="font-family:JetBrains Mono,monospace;font-size:10px;'
        'text-transform:uppercase;letter-spacing:.08em;color:#8a8a8a;'
        'margin:8px 0 6px;">Suggestions</div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(len(SUGGESTIONS), gap="small")
    for col, sug in zip(cols, SUGGESTIONS):
        with col:
            if st.button(sug, key=f"chip_{sug}", use_container_width=True):
                st.session_state.pending_query = sug
                st.rerun()
