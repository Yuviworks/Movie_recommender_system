import streamlit as st
import pickle
import pandas as pd
import difflib
import random

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CineAI · Smart Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_resource
def load_data():
    movies     = pickle.load(open('model/movies.pkl', 'rb'))
    similarity = pickle.load(open('model/similarity.pkl', 'rb'))
    return movies, similarity

movies, similarity = load_data()
movie_titles = movies['title'].tolist()

# ── Session state defaults ────────────────────────────────────────────────────
if "history"      not in st.session_state: st.session_state.history      = []
if "results"      not in st.session_state: st.session_state.results      = []
if "matched"      not in st.session_state: st.session_state.matched      = ""
if "alts"         not in st.session_state: st.session_state.alts         = []
if "liked"        not in st.session_state: st.session_state.liked        = set()
if "num_recs"     not in st.session_state: st.session_state.num_recs     = 10
if "searched"     not in st.session_state: st.session_state.searched     = False
if "surprise_key" not in st.session_state: st.session_state.surprise_key = 0

# ── Recommend function ────────────────────────────────────────────────────────
def recommend(movie_name: str, n: int = 10):
    close_matches = difflib.get_close_matches(movie_name, movie_titles, n=3, cutoff=0.35)
    if not close_matches:
        return None, [], []
    closest = close_matches[0]
    idx     = movies[movies.title == closest].index[0]
    scores  = sorted(enumerate(similarity[idx]), key=lambda x: x[1], reverse=True)
    recs    = [(movies.iloc[m[0]].title, round(m[1] * 100, 1)) for m in scores[1:n+1]]
    alts    = close_matches[1:] if len(close_matches) > 1 else []
    return closest, recs, alts

# ── Inject CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Inter:wght@300;400;500&display=swap" rel="stylesheet">

<style>
/* ═══ BASE ═══ */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stApp"] {
    background: #05080f !important;
    color: #e2e8f0;
    font-family: 'Inter', sans-serif;
    overflow-x: hidden;
}

#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="collapsedControl"] { display: none !important; }

[data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: 100% !important; }
[data-testid="stVerticalBlock"]      { gap: 0 !important; }

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #05080f; }
::-webkit-scrollbar-thumb { background: rgba(99,179,237,.4); border-radius: 99px; }

/* ═══ ANIMATED ORB BACKGROUND ═══ */
.bg-mesh { position:fixed; inset:0; z-index:0; pointer-events:none; overflow:hidden; }
.orb { position:absolute; border-radius:50%; filter:blur(100px); animation:drift linear infinite; opacity:.18; }
.orb-1 { width:600px;height:600px;background:#3b82f6;top:-200px;left:-150px;animation-duration:22s; }
.orb-2 { width:500px;height:500px;background:#8b5cf6;bottom:-150px;right:-100px;animation-duration:28s;animation-direction:reverse; }
.orb-3 { width:350px;height:350px;background:#06b6d4;top:40%;left:60%;animation-duration:18s;animation-delay:-9s; }
.orb-4 { width:280px;height:280px;background:#6366f1;top:20%;right:20%;animation-duration:34s;animation-delay:-4s; }
@keyframes drift {
    0%   { transform:translate(0,0) scale(1); }
    33%  { transform:translate(40px,-30px) scale(1.05); }
    66%  { transform:translate(-20px,40px) scale(.95); }
    100% { transform:translate(0,0) scale(1); }
}

/* ═══ HERO ═══ */
.hero {
    position:relative;z-index:1;
    display:flex;flex-direction:column;align-items:center;justify-content:center;
    min-height:86vh;padding:80px 24px 60px;text-align:center;
}
.badge {
    display:inline-flex;align-items:center;gap:8px;
    background:rgba(99,179,237,.1);border:1px solid rgba(99,179,237,.25);
    backdrop-filter:blur(12px);border-radius:99px;padding:6px 18px;
    font-size:11px;font-weight:500;letter-spacing:.15em;text-transform:uppercase;
    color:#93c5fd;margin-bottom:32px;animation:fadeUp .7s ease both;
}
.badge-dot {
    width:6px;height:6px;border-radius:50%;background:#3b82f6;
    box-shadow:0 0 8px #3b82f6;animation:pulse 2s infinite;
}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.5;transform:scale(1.3)}}
.hero-title {
    font-family:'Syne',sans-serif;font-size:clamp(48px,8vw,108px);
    font-weight:800;line-height:.95;letter-spacing:-.03em;color:#f1f5f9;
    margin-bottom:20px;animation:fadeUp .8s .1s ease both;
}
.hero-title .glow {
    background:linear-gradient(135deg,#60a5fa 0%,#a78bfa 50%,#38bdf8 100%);
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
    filter:drop-shadow(0 0 30px rgba(99,179,237,.3));
}
.hero-sub {
    font-size:17px;font-weight:300;color:rgba(226,232,240,.45);
    letter-spacing:.02em;max-width:480px;margin-bottom:48px;
    animation:fadeUp .9s .2s ease both;
}
.stat-row { display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-bottom:16px; }
.stat-chip {
    display:flex;align-items:center;gap:8px;
    background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);
    backdrop-filter:blur(12px);border-radius:10px;padding:8px 16px;
    font-size:12px;color:rgba(226,232,240,.55);
}
.stat-chip strong{color:#93c5fd;font-size:14px;font-weight:600;}

/* ═══ SEARCH PANEL ═══ */
.search-container { width:100%;max-width:640px;animation:fadeUp .9s .25s ease both; }

.search-container .stTextInput > div > div {
    background:rgba(255,255,255,.05)!important;
    border:1px solid rgba(255,255,255,.1)!important;
    border-radius:14px!important;backdrop-filter:blur(20px);
    transition:all .3s ease!important;box-shadow:0 4px 24px rgba(0,0,0,.2)!important;
}
.search-container .stTextInput > div > div:focus-within {
    border-color:rgba(99,179,237,.5)!important;
    box-shadow:0 0 0 3px rgba(59,130,246,.15),0 8px 40px rgba(0,0,0,.3)!important;
    background:rgba(255,255,255,.07)!important;
}
.search-container .stTextInput input {
    color:#f1f5f9!important;font-family:'Inter',sans-serif!important;
    font-size:16px!important;font-weight:400!important;
    padding:18px 20px!important;background:transparent!important;caret-color:#60a5fa;
}
.search-container .stTextInput input::placeholder{color:rgba(226,232,240,.25)!important;}
.search-container .stTextInput label{display:none!important;}

/* ═══ BUTTONS ═══ */
.stButton > button {
    font-family:'Inter',sans-serif!important;font-size:13px!important;
    font-weight:500!important;letter-spacing:.08em!important;
    border-radius:12px!important;border:none!important;
    transition:all .25s cubic-bezier(.23,1,.32,1)!important;cursor:pointer!important;
    background:rgba(255,255,255,.06)!important;color:#cbd5e1!important;
    border:1px solid rgba(255,255,255,.1)!important;padding:12px 24px!important;
}
.stButton > button:hover {
    background:rgba(255,255,255,.1)!important;
    border-color:rgba(255,255,255,.18)!important;
    transform:translateY(-2px)!important;box-shadow:0 8px 24px rgba(0,0,0,.25)!important;
}
.stButton > button[kind="primary"] {
    background:linear-gradient(135deg,#3b82f6 0%,#6366f1 100%)!important;
    color:#fff!important;border:none!important;padding:14px 28px!important;
    box-shadow:0 4px 24px rgba(59,130,246,.35)!important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow:0 8px 40px rgba(59,130,246,.55)!important;
    transform:translateY(-3px)!important;filter:brightness(1.1)!important;
}

/* ═══ SLIDER ═══ */
[data-baseweb="select"] > div {
    background:rgba(255,255,255,.05)!important;border:1px solid rgba(255,255,255,.1)!important;
    border-radius:12px!important;color:#e2e8f0!important;font-family:'Inter',sans-serif!important;
}
[data-baseweb="select"] svg{fill:rgba(226,232,240,.4)!important;}
.stSlider [role="slider"]{background:#3b82f6!important;box-shadow:0 0 12px rgba(59,130,246,.6)!important;}

/* ═══ SUGGESTIONS ═══ */
.suggestions-label{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:rgba(226,232,240,.3);margin-bottom:10px;}
.suggestions-strip{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;}
.sugg-pill {
    display:inline-block;background:rgba(59,130,246,.08);
    border:1px solid rgba(59,130,246,.2);border-radius:99px;padding:5px 14px;
    font-size:12px;color:#93c5fd;cursor:pointer;transition:all .2s;animation:fadeIn .4s ease both;
}
.sugg-pill:hover{background:rgba(59,130,246,.18);border-color:rgba(59,130,246,.45);transform:translateY(-1px);}

/* ═══ RESULTS ═══ */
.results-header{display:flex;align-items:baseline;gap:14px;margin-bottom:6px;}
.results-title{font-family:'Syne',sans-serif;font-size:28px;font-weight:700;color:#f1f5f9;letter-spacing:-.02em;}
.results-count{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:rgba(226,232,240,.3);}
.results-sub{font-size:13px;color:rgba(226,232,240,.4);margin-bottom:28px;}
.results-sub em{color:#93c5fd;font-style:normal;}

/* ═══ MOVIE CARDS ═══ */
.cards-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px;}
.mcard {
    position:relative;
    background:rgba(255,255,255,.04);
    backdrop-filter:blur(20px) saturate(160%);
    -webkit-backdrop-filter:blur(20px) saturate(160%);
    border:1px solid rgba(255,255,255,.08);
    border-radius:16px;padding:22px 18px 18px;
    transition:all .35s cubic-bezier(.23,1,.32,1);
    animation:cardIn .5s ease both;overflow:hidden;
}
.mcard::before {
    content:"";position:absolute;inset:0;
    background:radial-gradient(circle at 30% 20%,rgba(99,179,237,.07) 0%,transparent 70%);
    opacity:0;transition:opacity .35s;
}
.mcard:hover {
    transform:translateY(-8px) scale(1.015);
    border-color:rgba(99,179,237,.3);
    box-shadow:0 20px 60px rgba(0,0,0,.5),0 0 0 1px rgba(99,179,237,.15),inset 0 1px 0 rgba(255,255,255,.1);
    background:rgba(255,255,255,.07);
}
.mcard:hover::before{opacity:1;}
.mcard-top{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:16px;}
.mcard-rank{font-family:'Syne',sans-serif;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:rgba(99,179,237,.5);}
.mcard-score{font-size:10px;font-weight:500;color:rgba(226,232,240,.3);background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.08);border-radius:6px;padding:2px 8px;}
.mcard-score .score-val{color:#67e8f9;}
.mcard-icon{font-size:26px;margin-bottom:10px;}
.mcard-title{font-family:'Syne',sans-serif;font-size:14px;font-weight:600;color:#f1f5f9;line-height:1.4;letter-spacing:-.01em;margin-bottom:14px;}
.mcard-footer{display:flex;align-items:center;justify-content:space-between;}
.match-bar-bg{flex:1;height:3px;border-radius:99px;background:rgba(255,255,255,.07);margin-right:10px;overflow:hidden;}
.match-bar-fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#3b82f6,#8b5cf6);box-shadow:0 0 6px rgba(59,130,246,.5);}

.mcard:nth-child(1){animation-delay:.04s}.mcard:nth-child(2){animation-delay:.08s}
.mcard:nth-child(3){animation-delay:.12s}.mcard:nth-child(4){animation-delay:.16s}
.mcard:nth-child(5){animation-delay:.20s}.mcard:nth-child(6){animation-delay:.24s}
.mcard:nth-child(7){animation-delay:.28s}.mcard:nth-child(8){animation-delay:.32s}
.mcard:nth-child(9){animation-delay:.36s}.mcard:nth-child(10){animation-delay:.40s}

/* ═══ ALT MATCHES ═══ */
.alts-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:28px;}
.alts-label{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:rgba(226,232,240,.3);}
.alt-tag{background:rgba(139,92,246,.1);border:1px solid rgba(139,92,246,.25);border-radius:8px;padding:4px 12px;font-size:12px;color:#c4b5fd;cursor:pointer;transition:all .2s;}
.alt-tag:hover{background:rgba(139,92,246,.2);transform:translateY(-1px);}

/* ═══ HISTORY ═══ */
.history-wrap{margin-top:48px;padding-top:32px;border-top:1px solid rgba(255,255,255,.06);}
.history-title{font-family:'Syne',sans-serif;font-size:13px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:rgba(226,232,240,.3);margin-bottom:14px;}
.history-pills{display:flex;gap:8px;flex-wrap:wrap;}
.hist-pill{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);border-radius:99px;padding:5px 14px;font-size:12px;color:rgba(226,232,240,.5);cursor:pointer;transition:all .2s;}
.hist-pill:hover{background:rgba(255,255,255,.09);color:#e2e8f0;transform:translateY(-1px);}

/* ═══ LIKED ═══ */
.liked-section{margin-top:40px;padding-top:28px;border-top:1px solid rgba(239,68,68,.12);}
.liked-title{font-family:'Syne',sans-serif;font-size:13px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:rgba(252,165,165,.5);margin-bottom:14px;}
.liked-pills{display:flex;gap:8px;flex-wrap:wrap;}
.liked-pill{display:inline-flex;align-items:center;gap:6px;background:rgba(239,68,68,.07);border:1px solid rgba(239,68,68,.18);border-radius:99px;padding:5px 14px;font-size:12px;color:rgba(252,165,165,.7);}

/* ═══ WARNING ═══ */
.warn-box{display:flex;align-items:center;gap:12px;background:rgba(234,179,8,.07);border:1px solid rgba(234,179,8,.2);border-radius:14px;padding:14px 20px;font-size:13px;color:rgba(253,224,71,.75);backdrop-filter:blur(12px);}
.empty-state{text-align:center;padding:80px 20px;color:rgba(226,232,240,.2);font-family:'Syne',sans-serif;font-size:24px;font-weight:600;letter-spacing:-.01em;}
.empty-state span{display:block;font-size:48px;margin-bottom:16px;}

/* ═══ FOOTER ═══ */
.site-footer{text-align:center;padding:40px 24px;border-top:1px solid rgba(255,255,255,.05);color:rgba(226,232,240,.15);font-size:11px;letter-spacing:.1em;text-transform:uppercase;}

/* ═══ KEYFRAMES ═══ */
@keyframes fadeUp{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:translateY(0)}}
@keyframes fadeIn{from{opacity:0;transform:scale(.95)}to{opacity:1;transform:scale(1)}}
@keyframes cardIn{from{opacity:0;transform:translateY(18px) scale(.97)}to{opacity:1;transform:translateY(0) scale(1)}}

[data-testid="stMarkdownContainer"] p{color:inherit!important;}
</style>
""", unsafe_allow_html=True)

# ── Animated background ───────────────────────────────────────────────────────
st.markdown("""
<div class="bg-mesh">
  <div class="orb orb-1"></div><div class="orb orb-2"></div>
  <div class="orb orb-3"></div><div class="orb orb-4"></div>
</div>
""", unsafe_allow_html=True)

# ── HERO ──────────────────────────────────────────────────────────────────────
total_movies = len(movie_titles)
st.markdown(f"""
<div class="hero">
  <div class="badge"><span class="badge-dot"></span> AI-Powered &nbsp;·&nbsp; Content Similarity Engine</div>
  <div class="hero-title">Discover Your<br><span class="glow">Next Film</span></div>
  <div class="hero-sub">Type a movie you love and we'll surface films you'll be obsessed with.</div>
  <div class="stat-row">
    <div class="stat-chip">🎬 <strong>{total_movies:,}</strong>&nbsp;movies indexed</div>
    <div class="stat-chip">⚡ <strong>Instant</strong>&nbsp;recommendations</div>
    <div class="stat-chip">🤖 <strong>ML</strong>&nbsp;similarity matching</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Search panel ──────────────────────────────────────────────────────────────
_, centre, _ = st.columns([1, 2.2, 1])
with centre:
    st.markdown('<div class="search-container">', unsafe_allow_html=True)

    movie_input = st.text_input(
        "Movie", placeholder="e.g. Inception, The Dark Knight…",
        label_visibility="collapsed",
        key=f"movie_input_{st.session_state.surprise_key}"
    )

    col_btn, col_surp, col_clear = st.columns([3, 2, 1.5])
    with col_btn:
        search_btn  = st.button("🔍  Find Similar Films", use_container_width=True, type="primary")
    with col_surp:
        surprise_btn = st.button("🎲  Surprise Me", use_container_width=True)
    with col_clear:
        clear_btn   = st.button("✕  Clear", use_container_width=True)

    st.markdown("<div style='margin-top:16px;'>", unsafe_allow_html=True)
    num_recs = st.slider("Recommendations", 3, 20, st.session_state.num_recs, label_visibility="visible")
    st.session_state.num_recs = num_recs
    st.markdown("</div>", unsafe_allow_html=True)

    # Quick picks
    popular = ["Inception", "The Dark Knight", "Interstellar", "Avengers", "Titanic", "The Matrix"]
    available = [m for m in popular if any(m.lower() in t.lower() for t in movie_titles)]
    if available:
        pills_html = "".join(f'<span class="sugg-pill">🎬 {p}</span>' for p in available)
        st.markdown(f'<div style="margin-top:16px;"><div class="suggestions-label">✦ Quick picks</div><div class="suggestions-strip">{pills_html}</div></div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ── Autocomplete hints ────────────────────────────────────────────────────────
if movie_input and len(movie_input) >= 2:
    hints = difflib.get_close_matches(movie_input, movie_titles, n=4, cutoff=0.3)
    if hints:
        _, hc, _ = st.columns([1, 2.2, 1])
        with hc:
            hint_html = "".join(f'<span class="sugg-pill">🎥 {h}</span>' for h in hints)
            st.markdown(f'<div style="margin-top:8px;"><div class="suggestions-label">Did you mean…</div><div class="suggestions-strip">{hint_html}</div></div>', unsafe_allow_html=True)

# ── Actions ───────────────────────────────────────────────────────────────────
if surprise_btn:
    picked = random.choice(movie_titles)
    st.session_state.surprise_key += 1
    matched, results, alts = recommend(picked, num_recs)
    st.session_state.results  = results
    st.session_state.matched  = matched
    st.session_state.alts     = alts
    if matched and matched not in st.session_state.history:
        st.session_state.history.insert(0, matched)
    st.session_state.searched = True

if clear_btn:
    st.session_state.results  = []
    st.session_state.matched  = ""
    st.session_state.alts     = []
    st.session_state.searched = False
    st.rerun()

if search_btn:
    if not movie_input.strip():
        _, wc, _ = st.columns([1, 2.2, 1])
        with wc:
            st.markdown('<div class="warn-box">⚠️ &nbsp; Please type a movie title first.</div>', unsafe_allow_html=True)
    else:
        matched, results, alts = recommend(movie_input.strip(), num_recs)
        st.session_state.results  = results
        st.session_state.matched  = matched
        st.session_state.alts     = alts
        if matched and matched not in st.session_state.history:
            st.session_state.history.insert(0, matched)
        st.session_state.searched = True

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.searched:
    st.markdown("<div style='height:48px'></div>", unsafe_allow_html=True)
    _, rc, _ = st.columns([0.15, 3, 0.15])
    with rc:
        results = st.session_state.results
        matched = st.session_state.matched
        alts    = st.session_state.alts

        if not results:
            st.markdown('<div class="empty-state"><span>🔭</span>No results found — try a different title.</div>', unsafe_allow_html=True)
        else:
            if alts:
                alt_tags = "".join(f'<span class="alt-tag">🎬 {a}</span>' for a in alts)
                st.markdown(f'<div class="alts-row"><span class="alts-label">Also try →</span>{alt_tags}</div>', unsafe_allow_html=True)

            st.markdown(f"""
            <div class="results-header">
              <div class="results-title">Your Recommendations</div>
              <div class="results-count">{len(results)} films</div>
            </div>
            <div class="results-sub">Matched to <em>{matched}</em> · sorted by similarity</div>
            """, unsafe_allow_html=True)

            icons = ["🎬","🎭","🎥","🎞","📽","🎦","✨","🌌","🔥","💫",
                     "🌊","🎪","🎠","🎡","⚡","🌟","🪐","🎯","🎲","🎗"]

            # Cards
            st.markdown('<div class="cards-grid">', unsafe_allow_html=True)
            for i, (title, score) in enumerate(results):
                st.markdown(f"""
                <div class="mcard">
                  <div class="mcard-top">
                    <div class="mcard-rank">#{i+1:02d}</div>
                    <div class="mcard-score"><span class="score-val">{score}%</span> match</div>
                  </div>
                  <div class="mcard-icon">{icons[i % len(icons)]}</div>
                  <div class="mcard-title">{title}</div>
                  <div class="mcard-footer">
                    <div class="match-bar-bg">
                      <div class="match-bar-fill" style="width:{min(int(score),100)}%"></div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── Watchlist (functional like buttons) ───────────────────────────
            st.markdown("<div style='margin-top:32px;'>", unsafe_allow_html=True)
            st.markdown('<div class="history-title" style="margin-bottom:12px;">❤️ &nbsp;Save to Watchlist</div>', unsafe_allow_html=True)
            liked_cols = st.columns(min(5, len(results)))
            for i, (title, _) in enumerate(results):
                with liked_cols[i % 5]:
                    is_liked = title in st.session_state.liked
                    if st.button(f"{'❤️' if is_liked else '🤍'} {title[:18]}{'…' if len(title)>18 else ''}",
                                 key=f"like_{title}", use_container_width=True):
                        if is_liked:
                            st.session_state.liked.discard(title)
                        else:
                            st.session_state.liked.add(title)
                        st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

            # Watchlist display
            if st.session_state.liked:
                pills = "".join(f'<span class="liked-pill">❤️ {t}</span>' for t in sorted(st.session_state.liked))
                st.markdown(f'<div class="liked-section"><div class="liked-title">❤️ Your Watchlist ({len(st.session_state.liked)})</div><div class="liked-pills">{pills}</div></div>', unsafe_allow_html=True)

            # History
            if st.session_state.history:
                pills = "".join(f'<span class="hist-pill">🕒 {h}</span>' for h in st.session_state.history[:8])
                st.markdown(f'<div class="history-wrap"><div class="history-title">Recent Searches</div><div class="history-pills">{pills}</div></div>', unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='height:60px'></div>
<div class="site-footer">CineAI &nbsp;·&nbsp; Content-Based Similarity Engine &nbsp;·&nbsp; Built with Streamlit</div>
""", unsafe_allow_html=True)