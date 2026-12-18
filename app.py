import io
import json
import math
import random
import struct
import time
import wave

import joblib
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


# =========================================================
# ADAPTIFMATH IX
# Aplikasi belajar Transformasi Geometri kelas IX
# =========================================================

st.set_page_config(
    page_title="AdaptifMath IX",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

SUB = ["Translasi", "Refleksi", "Rotasi", "Dilatasi"]
IKON = ["➡️", "↔️", "🔄", "🔍"]
TINGKAT = ["mudah", "sedang", "sulit"]

# File pendukung harus berada satu folder dengan app.py:
# - soal.json
# - model.pkl
try:
    with open("soal.json", "r", encoding="utf-8") as file:
        SOAL = json.load(file)
except FileNotFoundError:
    st.error("File soal.json tidak ditemukan. Letakkan soal.json dalam folder yang sama dengan app.py.")
    st.stop()

try:
    MODEL, _ = joblib.load("model.pkl")
except Exception:
    try:
        MODEL = joblib.load("model.pkl")
    except FileNotFoundError:
        st.error("File model.pkl tidak ditemukan. Letakkan model.pkl dalam folder yang sama dengan app.py.")
        st.stop()
    except Exception as error:
        st.error(f"Model tidak dapat dibuka: {error}")
        st.stop()

MATERI = {
    "Translasi": (
        "Seperti menggeser bidak catur: posisinya pindah, bentuk dan ukurannya tetap.",
        "A(x, y) → A'(x + a, y + b). a > 0 ke kanan, a < 0 ke kiri, b > 0 ke atas, b < 0 ke bawah.",
        "Dua translasi T(a, b) lalu T(c, d): A''(x + a + c, y + b + d).",
    ),
    "Refleksi": (
        "Seperti bercermin: jarak bayangan ke cermin sama dengan jarak benda ke cermin.",
        "Sumbu X: (x, −y) · Sumbu Y: (−x, y) · Pusat O: (−x, −y) · y = x: (y, x) · y = −x: (−y, −x)",
        "Refleksi ke sumbu X lalu sumbu Y sama dengan refleksi terhadap pusat O.",
    ),
    "Rotasi": (
        "Seperti jarum jam yang berputar pada poros O(0, 0).",
        "90° searah jarum jam: (y, −x) · 90° berlawanan: (−y, x) · 180°: (−x, −y)",
        "Dua kali rotasi 90° ke arah yang sama menghasilkan rotasi 180°.",
    ),
    "Dilatasi": (
        "Seperti memperbesar atau memperkecil foto dari pusat O.",
        "A(x, y) → A'(kx, ky). k > 1 diperbesar, 0 < k < 1 diperkecil.",
        "Luas bayangan = k² × luas awal.",
    ),
}

# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

ss = st.session_state


def kuis_baru():
    # 12 soal: 3 soal untuk setiap materi.
    ss.kuis = [
        random.choice([i * 6 + j * 2, i * 6 + j * 2 + 1])
        for i in range(4)
        for j in range(3)
    ]
    ss.opsi = {n: random.sample(SOAL[n][1], 4) for n in range(24)}
    ss.hasil = None
    ss.mulai = time.time()
    ss.ke = ss.get("ke", 0) + 1


def reset():
    kuis_baru()
    ss.kode = ""
    ss.bintang = 0
    ss.dapat = set()
    ss.lat = None
    ss.page = "Awal"
    ss.dilihat = set()
    ss.asal = "Awal"
    ss.gelap = False
    ss.vol = 50
    ss.pencarian = ""


def go(page):
    if page in ("Profil", "Settings"):
        ss.asal = ss.page
    ss.page = page


if "page" not in ss:
    reset()

# Pastikan state lama tetap memiliki semua properti yang dibutuhkan.
for key, default in {
    "kode": "",
    "bintang": 0,
    "dapat": set(),
    "lat": None,
    "hasil": None,
    "ke": 0,
    "dilihat": set(),
    "asal": "Awal",
    "gelap": False,
    "vol": 50,
    "pencarian": "",
}.items():
    if key not in ss:
        ss[key] = default


# ---------------------------------------------------------
# CSS / TAMPILAN
# ---------------------------------------------------------

css = r"""
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900&display=swap');

:root {
    --navy: #102c69;
    --blue: #438fe9;
    --blue2: #73b9f7;
    --light-blue: #eaf5ff;
    --text: #18346e;
    --muted: #64799f;
    --white: #ffffff;
}

.stApp {
    background: #f3f8ff;
    color: var(--text);
    font-family: 'Nunito', sans-serif;
}

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.2rem;
    padding-bottom: 2.5rem;
}

h1, h2, h3, h4, p, label, span, div {
    font-family: 'Nunito', sans-serif;
}

h1, h2, h3, h4 {
    color: var(--navy);
    font-weight: 900 !important;
}

p {
    color: #40577f;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #edf5ff 100%);
    border-right: 1px solid #dceaff;
    box-shadow: 4px 0 22px rgba(47, 105, 174, .07);
    min-width: 260px;
    max-width: 260px;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.1rem;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: .45rem;
}

.brand-box {
    text-align: center;
    padding: 12px 8px 18px;
    margin-bottom: 12px;
}

.brand-icon {
    font-size: 3.4rem;
    line-height: 1.1;
    margin-bottom: 8px;
}

.brand-name {
    color: #123579;
    font-size: 1.45rem;
    font-weight: 900;
    letter-spacing: -.7px;
}

.brand-tagline {
    color: #6591c9;
    font-size: .78rem;
    font-weight: 700;
}

.side-caption {
    color: #7c91b5;
    font-size: .72rem;
    font-weight: 900;
    letter-spacing: 1.4px;
    padding: 8px 12px 2px;
}

[data-testid="stSidebar"] .stButton button {
    width: 100%;
    min-height: 2.85rem;
    border: 0;
    border-radius: 15px;
    background: transparent;
    color: #193a78;
    box-shadow: none;
    font-weight: 800;
    text-align: left;
    justify-content: flex-start;
    padding: 0 14px;
    transition: .18s ease;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #e4f1ff;
    color: #126bd0;
    transform: translateX(3px);
}

[data-testid="stSidebar"] .stButton button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
    background: linear-gradient(100deg, #438fe9, #58a9f4);
    color: white !important;
    box-shadow: 0 6px 15px rgba(61, 142, 230, .22);
}

[data-testid="stSidebar"] .stButton button[kind="primary"] p,
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] p {
    color: white !important;
}

.sidebar-profile {
    background: #ffffff;
    border: 1px solid #e0edff;
    border-radius: 18px;
    padding: 12px;
    margin-top: 14px;
    color: #244276;
    font-size: .86rem;
}

/* BUTTONS */
.stButton button {
    border-radius: 14px;
    border: 1px solid #d9e9ff;
    background: #ffffff;
    color: #18366f;
    font-weight: 800;
    min-height: 2.7rem;
    transition: .2s ease;
    box-shadow: 0 4px 12px rgba(41, 94, 153, .07);
}

.stButton button:hover {
    border-color: #80bafa;
    color: #126bd0;
    transform: translateY(-2px);
    box-shadow: 0 8px 18px rgba(41, 94, 153, .13);
}

.stButton button[kind="primary"],
[data-testid="stBaseButton-primary"] {
    background: linear-gradient(100deg, #438fe9, #60b4f5);
    color: #ffffff !important;
    border: 0;
    box-shadow: 0 6px 16px rgba(61, 142, 230, .2);
}

.stButton button[kind="primary"] p,
[data-testid="stBaseButton-primary"] p {
    color: #ffffff !important;
}

/* HOME TOP BAR */
.top-search {
    background: #ffffff;
    border: 1px solid #e0edff;
    border-radius: 999px;
    padding: 12px 20px;
    color: #7185a8;
    box-shadow: 0 5px 18px rgba(42, 100, 160, .06);
    font-size: .95rem;
    margin-bottom: 18px;
}

/* HOME HERO */
.hero-home {
    position: relative;
    overflow: hidden;
    border-radius: 28px;
    padding: 30px 38px;
    min-height: 205px;
    background: linear-gradient(110deg, #72c4f7 0%, #8bcdf9 48%, #d6efff 100%);
    box-shadow: 0 10px 24px rgba(50, 130, 205, .17);
    margin-bottom: 24px;
}

.hero-home:before {
    content: "";
    position: absolute;
    width: 320px;
    height: 320px;
    border-radius: 50%;
    right: 7%;
    top: -190px;
    background: rgba(255,255,255,.28);
}

.hero-home:after {
    content: "✦   ☁       ✈";
    position: absolute;
    right: 5%;
    bottom: 22px;
    color: rgba(255,255,255,.88);
    font-size: 2.5rem;
    letter-spacing: 12px;
}

.hero-title {
    position: relative;
    z-index: 1;
    color: #082c70;
    font-size: clamp(2.2rem, 4vw, 3.6rem);
    line-height: 1.08;
    font-weight: 900;
    letter-spacing: -1.4px;
    text-shadow: 0 2px 0 rgba(255,255,255,.5);
}

.hero-subtitle {
    position: relative;
    z-index: 1;
    color: #092c69;
    font-size: 1.35rem;
    font-weight: 900;
    margin-top: 7px;
}

.hero-description {
    position: relative;
    z-index: 1;
    color: #244b83;
    font-size: 1rem;
    font-weight: 700;
}

.hero-illustration {
    position: absolute;
    right: 5%;
    bottom: -14px;
    z-index: 1;
    font-size: 6.5rem;
    filter: drop-shadow(0 8px 5px rgba(33, 91, 155, .12));
}

/* MENU CARDS */
.feature-card {
    min-height: 116px;
    border-radius: 24px;
    padding: 17px 18px;
    display: flex;
    align-items: center;
    gap: 15px;
    border: 1px solid rgba(100, 150, 210, .2);
    box-shadow: 0 6px 16px rgba(43, 91, 148, .09);
    margin-bottom: 4px;
}

.feature-icon {
    width: 78px;
    min-width: 78px;
    height: 78px;
    border-radius: 22px;
    display: grid;
    place-items: center;
    font-size: 3rem;
    background: rgba(255,255,255,.55);
}

.feature-title {
    color: #102d6a;
    font-size: 1.16rem;
    font-weight: 900;
    line-height: 1.25;
}

.feature-desc {
    color: #526b91;
    font-size: .9rem;
    font-weight: 600;
    margin-top: 4px;
}

.feature-arrow {
    margin-left: auto;
    width: 35px;
    min-width: 35px;
    height: 35px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    background: rgba(255,255,255,.68);
    color: #3c8fe8;
    font-size: 1.25rem;
    font-weight: 900;
}

.card-blue { background: linear-gradient(120deg,#f5fbff,#d8efff); }
.card-yellow { background: linear-gradient(120deg,#fffaf0,#ffedc7); }
.card-pink { background: linear-gradient(120deg,#fff4fa,#fbd8ed); }
.card-green { background: linear-gradient(120deg,#f2fff7,#d5f5e3); }
.card-purple { background: linear-gradient(120deg,#faf7ff,#e6ddff); }
.card-cyan { background: linear-gradient(120deg,#f0fcff,#d5f4f8); }

.section-card {
    background: #ffffff;
    border: 1px solid #e2edff;
    border-radius: 24px;
    padding: 20px 22px;
    min-height: 190px;
    box-shadow: 0 6px 18px rgba(43, 91, 148, .07);
}

.section-heading {
    color: #17346e;
    font-size: 1.12rem;
    font-weight: 900;
    margin-bottom: 12px;
}

.quote-text {
    background: #edf6ff;
    border-radius: 18px;
    padding: 17px 19px;
    color: #19366f;
    font-weight: 800;
    line-height: 1.6;
}

.progress-ring {
    width: 112px;
    height: 112px;
    border-radius: 50%;
    background: conic-gradient(#43bea9 var(--progress), #e5f1f7 0);
    display: grid;
    place-items: center;
    margin: 6px auto;
}

.progress-ring-inner {
    width: 82px;
    height: 82px;
    border-radius: 50%;
    background: white;
    display: grid;
    place-items: center;
    color: #14346e;
    font-size: 1.5rem;
    font-weight: 900;
}

/* OTHER PAGES */
.rumus-card {
    background: #ffffff;
    border: 1px solid #e1edff;
    border-left: 7px solid #438fe9;
    border-radius: 18px;
    padding: 16px 20px;
    margin: 10px 0;
    box-shadow: 0 4px 13px rgba(41, 94, 153, .06);
    color: #18366f;
    line-height: 1.8;
}

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stExpander"] {
    background: #ffffff;
    border: 1px solid #e0edff;
    border-radius: 18px;
}

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #438fe9, #55c5d5);
}

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #e0edff;
    padding: 14px;
    border-radius: 16px;
}

.stAlert {
    border-radius: 14px;
}

@media (max-width: 800px) {
    .hero-home { padding: 24px; min-height: 185px; }
    .hero-illustration { font-size: 4rem; right: 3%; opacity: .7; }
    .hero-title { font-size: 2.2rem; }
    .hero-subtitle { font-size: 1.05rem; }
    .feature-card { min-height: 100px; padding: 12px; gap: 10px; }
    .feature-icon { width: 58px; min-width: 58px; height: 58px; font-size: 2.2rem; }
    .feature-title { font-size: .98rem; }
}
"""

if ss.gelap:
    css += r"""
    .stApp { background: #101a2e; color: #e8efff; }
    h1, h2, h3, h4, p { color: #e8efff; }
    [data-testid="stSidebar"] { background: #17243b; }
    [data-testid="stSidebar"] .stButton button { color: #e8efff; }
    .section-card, .rumus-card, [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stExpander"], [data-testid="stMetric"] {
        background: #1b2b47; color: #e8efff; border-color: #304766;
    }
    .section-heading, .feature-title { color: #e8efff; }
    .feature-desc, p { color: #c4d4f2; }
    .quote-text { background: #263b5e; color: #e8efff; }
    .progress-ring-inner { background: #1b2b47; color: #e8efff; }
    .top-search { background: #1b2b47; border-color: #304766; }
    """
if ss.page in ("Awal", "Profil", "Settings"):
    css += r"""
    [data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stExpandSidebarButton"] { display: none; }
    """

st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------
# FUNGSI BANTUAN
# ---------------------------------------------------------

def bunyi():
    if ss.vol:
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(8000)
            frames = b"".join(
                struct.pack("<h", int(ss.vol * 200 * math.sin(i * .55)))
                for i in range(2000)
            )
            wav_file.writeframes(frames)
        st.audio(buffer.getvalue(), format="audio/wav", autoplay=True)


@st.dialog("📖 Panduan Belajar")
def panduan():
    st.write(
        "1. Isi menu profil.\n\n"
        "2. Pelajari materi dan kenali rumus.\n\n"
        "3. Coba latihan dan kumpulkan bintang.\n\n"
        "4. Kerjakan kuis yang terdiri dari 12 soal.\n\n"
        "5. Lihat hasil dan rekomendasi belajar."
    )
    if st.button("Mengerti 👍", use_container_width=True, type="primary"):
        go("Beranda" if ss.kode else "Profil")
        st.rerun()


def tanya(n, kunci):
    pilihan = st.radio(
        SOAL[n][0],
        ss.opsi[n],
        index=None,
        key=kunci,
    )
    if pilihan == SOAL[n][1][0]:
        st.success(f"🎉 Benar! Pembahasan: {SOAL[n][2]}")
        if kunci not in ss.dapat:
            ss.dapat.add(kunci)
            ss.bintang += 1
            bunyi()
    elif pilihan:
        st.error("💪 Belum tepat, coba lagi.")


def coba(i):
    titik_awal = [(1, 1), (3, 1), (3, 2)]
    kiri, kanan = st.columns([3, 2])

    with kanan:
        if i == 0:
            a = st.slider("Geser mendatar", -3, 3, 2)
            b = st.slider("Geser tegak", -3, 3, 1)
            fungsi = lambda x, y: (x + a, y + b)
        elif i == 1:
            cermin = st.selectbox("Pilih cermin", ["Sumbu X", "Sumbu Y", "y = x", "y = −x"])
            fungsi = {
                "Sumbu X": lambda x, y: (x, -y),
                "Sumbu Y": lambda x, y: (-x, y),
                "y = x": lambda x, y: (y, x),
                "y = −x": lambda x, y: (-y, -x),
            }[cermin]
        elif i == 2:
            putaran = st.select_slider(
                "Putaran",
                ["90° searah", "0°", "90° berlawanan", "180°"],
                value="90° berlawanan",
            )
            fungsi = {
                "90° searah": lambda x, y: (y, -x),
                "0°": lambda x, y: (x, y),
                "90° berlawanan": lambda x, y: (-y, x),
                "180°": lambda x, y: (-x, -y),
            }[putaran]
        else:
            skala = st.slider("Faktor skala k", 0.5, 2.0, 1.5, 0.5)
            fungsi = lambda x, y: (skala * x, skala * y)

    bayangan = [fungsi(*point) for point in titik_awal]
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    for points, color, label in (
        (titik_awal, "green", "Bentuk awal"),
        (bayangan, "orange", "Bayangan"),
    ):
        xs, ys = zip(*points)
        ax.fill(xs, ys, color=color, alpha=.35, label=label)
        ax.plot(xs + (xs[0],), ys + (ys[0],), color=color, linewidth=2)
    ax.set(xlim=(-7, 7), ylim=(-7, 7), aspect="equal")
    ax.axhline(0, color="gray", linewidth=.8)
    ax.axvline(0, color="gray", linewidth=.8)
    ax.grid(alpha=.25)
    ax.legend(fontsize=8)
    kiri.pyplot(fig)
    plt.close(fig)

    kanan.info(f"Titik (3, 2) menjadi {fungsi(3, 2)}. Hijau: awal, oranye: bayangan.")


WARNA = ["#438fe9", "#9b75e8", "#e6a12c", "#36b9aa"]


def kartu(i, isi):
    st.markdown(
        f"<div class='rumus-card' style='border-left-color:{WARNA[i]}'>{isi}</div>",
        unsafe_allow_html=True,
    )


def feature_card(icon, title, desc, css_class):
    st.markdown(
        f"""
        <div class="feature-card {css_class}">
            <div class="feature-icon">{icon}</div>
            <div>
                <div class="feature-title">{title}</div>
                <div class="feature-desc">{desc}</div>
            </div>
            <div class="feature-arrow">›</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


MENU = [
    ("🏠  Beranda", "Beranda"),
    ("📘  Belajar Materi", "Materi"),
    ("📐  Kenali Rumus", "Rumus"),
    ("🎯  Coba Latihan", "Latihan"),
    ("📝  Siap Kuis", "Kuis"),
    ("🏆  Cek Hasil", "Hasil"),
    ("💡  Rekomendasi", "Rekomendasi"),
]


# ---------------------------------------------------------
# HALAMAN AWAL
# ---------------------------------------------------------

# Menu belajar terkunci sampai profil diisi.
if ss.page not in ("Awal", "Profil") and not ss.kode:
    ss.page = "Profil"
    st.rerun()

@st.dialog("✅ Jawaban Terkirim")
def terkirim():
    st.write("Jawaban telah terkirim, silakan cek hasil.")
    if st.button("Cek Hasil 🏆", type="primary", use_container_width=True):
        go("Hasil")
        st.rerun()


p = ss.page

if p == "Awal":
    st.markdown(
        """
        <div class="hero-home" style="text-align:center; min-height:260px;">
            <div class="hero-illustration" style="right:8%; bottom:0;">📚</div>
            <div style="font-size:4.2rem; position:relative; z-index:2;">📐</div>
            <div class="hero-title" style="font-size:2.8rem;">AdaptifMath IX</div>
            <div class="hero-subtitle">Belajar · Berlatih · Raih Prestasi</div>
            <div class="hero-description">Yuk, jelajahi transformasi geometri dengan cara menyenangkan!</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    tengah = st.columns([1, 2, 1])[1]
    if tengah.button("🚀 Mulai Belajar", type="primary", use_container_width=True):
        panduan()
    tengah.button("🎓 Profil Siswa", on_click=go, args=("Profil",), use_container_width=True)


# ---------------------------------------------------------
# HALAMAN PROFIL
# ---------------------------------------------------------

elif p == "Profil":
    st.markdown(
        f"""
        <div class="hero-home" style="text-align:center;">
            <div class="hero-title" style="font-size:2.5rem;">🎓 Profil Siswa</div>
            <div class="hero-subtitle">⭐ {ss.bintang} bintang terkumpul</div>
            <div class="hero-description">Lengkapi kode atau inisial untuk menyimpan progres belajarmu.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        kode = st.text_input("Kode / inisial siswa (bukan nama lengkap)", ss.kode, max_chars=10)
        if st.button("💾 Simpan Profil", type="primary", use_container_width=True):
            if kode.strip():
                ss.kode = kode.strip()
                go("Beranda")
                st.rerun()
            else:
                st.warning("Kode atau inisial wajib diisi sebelum lanjut belajar.")
    st.button("← Kembali", on_click=go, args=(ss.asal,), use_container_width=True)


# ---------------------------------------------------------
# HALAMAN PENGATURAN
# ---------------------------------------------------------

elif p == "Settings":
    st.markdown(
        """
        <div class="hero-home" style="text-align:center;">
            <div class="hero-title" style="font-size:2.5rem;">⚙️ Pengaturan</div>
            <div class="hero-description">Atur tampilan dan suara aplikasi.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.toggle("🌙 Mode Gelap", key="gelap")
        st.slider("🔊 Volume suara", 0, 100, key="vol")
    st.warning("Menghapus data akan mengatur ulang bintang, progres, dan hasil kuis.")
    if st.button("🗑️ Hapus Semua Data", use_container_width=True):
        reset()
        st.success("Data aplikasi telah diatur ulang.")
        st.rerun()
    st.button("← Kembali", on_click=go, args=(ss.asal,), use_container_width=True)


# ---------------------------------------------------------
# HALAMAN UTAMA DENGAN SIDEBAR
# ---------------------------------------------------------

else:
    # Sidebar
    st.sidebar.markdown(
        """
        <div class="brand-box">
            <div class="brand-icon">📚⭐</div>
            <div class="brand-name">AdaptifMath IX</div>
            <div class="brand-tagline">Belajar · Berlatih · Raih Prestasi</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Tombol Beranda ditempatkan di atas judul MENU UTAMA.
    st.sidebar.button(
        "🏠  Beranda",
        key="menu_Beranda",
        on_click=go,
        args=("Beranda",),
        type="primary" if p == "Beranda" else "secondary",
        use_container_width=True,
    )

    # Judul MENU UTAMA berada tepat di bawah tombol Beranda.
    st.sidebar.markdown(
        '<div class="side-caption">MENU UTAMA</div>',
        unsafe_allow_html=True,
    )

    # Tampilkan menu selain Beranda.
    for label, tujuan in MENU[1:]:
        st.sidebar.button(
            label,
            key="menu_" + tujuan,
            on_click=go,
            args=(tujuan,),
            type="primary" if p == tujuan else "secondary",
            use_container_width=True,
        )

    st.sidebar.markdown('<div class="side-caption">AKUN</div>', unsafe_allow_html=True)
    st.sidebar.button("🎓  Profil", key="menu_profil", on_click=go, args=("Profil",), use_container_width=True)
    st.sidebar.button("↩️  Keluar", key="menu_keluar", on_click=go, args=("Awal",), use_container_width=True)

    st.sidebar.markdown(
        f"""
        <div class="sidebar-profile">
            <b>👤 {ss.kode or 'Siswa'}</b><br>
            ⭐ {ss.bintang} bintang terkumpul
        </div>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------
    # BERANDA
    # -----------------------------------------------------

    if p == "Beranda":
        # Baris pencarian.
        st.markdown(
            '<div class="top-search">🔎 &nbsp; Cari materi, rumus, atau latihan...</div>',
            unsafe_allow_html=True,
        )

        nama = "".join(char for char in ss.kode if char.isalnum()) or "Siswa"

        st.markdown(
            f"""
            <div class="hero-home">
                <div class="hero-title">Halo, {nama}! 👋</div>
                <div class="hero-subtitle">Semangat belajar hari ini!</div>
                <div class="hero-description">
                    Jadi lebih pintar, raih masa depan yang lebih baik ✨
                </div>
                <div class="hero-illustration">🎓📚✏️</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Enam kartu menu utama, dua baris.
        row1 = st.columns(3, gap="medium")
        cards1 = [
            ("📖", "Belajar Materi", "Pahami konsepnya!", "card-blue", "Materi"),
            ("📐", "Kenali Rumus", "Ringkas dan jelas!", "card-yellow", "Rumus"),
            ("🎯", "Coba Latihan", "Uji kemampuanmu!", "card-pink", "Latihan"),
        ]
        for col, item in zip(row1, cards1):
            with col:
                feature_card(*item[:4])
                if st.button("Buka materi  ›" if item[4] == "Materi" else "Buka  ›", key="home_" + item[4], use_container_width=True):
                    go(item[4])
                    st.rerun()

        row2 = st.columns(3, gap="medium")
        cards2 = [
            ("🏆", "Siap Kuis", "Tantang dirimu!", "card-green", "Kuis"),
            ("📋", "Cek Hasil", "Lihat nilaimu!", "card-purple", "Hasil"),
            ("💡", "Rekomendasi", "Saran belajarmu!", "card-cyan", "Rekomendasi"),
        ]
        for col, item in zip(row2, cards2):
            with col:
                feature_card(*item[:4])
                if st.button("Mulai  ›", key="home_" + item[4], use_container_width=True):
                    go(item[4])
                    st.rerun()

        st.write("")
        kiri, kanan = st.columns([1, 1], gap="large")

        with kiri:
            st.markdown(
                """
                <div class="section-card">
                    <div class="section-heading">📣 Motivasi Hari Ini</div>
                    <div class="quote-text">
                        “Belajar sedikit demi sedikit, akan membawa kamu pada hasil yang besar.”
                        <br><br>Terus semangat dan jangan takut mencoba! 💙
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with kanan:
            jumlah_materi = len(ss.dilihat)
            hasil = ss.hasil
            nilai = round(hasil["benar"] / 12 * 100) if hasil else 0
            progres = int(jumlah_materi / 4 * 100)
            status_kuis = "Kuis sudah selesai" if hasil else "Kuis belum dikerjakan"

            st.markdown(
                f"""
                <div class="section-card">
                    <div class="section-heading">📊 Progress Belajar</div>
                    <div style="display:flex; align-items:center; gap:20px;">
                        <div class="progress-ring" style="--progress:{progres}%;">
                            <div class="progress-ring-inner">{progres}%</div>
                        </div>
                        <div style="flex:1;">
                            <div style="font-weight:700;color:#60769b;">Materi dipelajari</div>
                            <div style="font-size:1.1rem;font-weight:900;color:#17346e;">
                                {jumlah_materi} dari 4 materi
                            </div>
                            <div style="font-size:.85rem;color:#60769b;margin-top:8px;">{status_kuis}</div>
                            <div style="font-size:.85rem;color:#60769b;">Nilai kuis: {nilai}</div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Lihat Detail Progress  →", key="detail_progress", use_container_width=True):
                go("Hasil" if hasil else "Materi")
                st.rerun()

    # -----------------------------------------------------
    # BELAJAR MATERI
    # -----------------------------------------------------

    elif p == "Materi":
        st.title("📚 Belajar Materi")
        pilihan_materi = st.radio("Pilih materi", SUB, horizontal=True)
        i = SUB.index(pilihan_materi)
        ss.dilihat.add(i)

        kartu(i, f"<b>{IKON[i]} {SUB[i]}</b><br>{MATERI[SUB[i]][0]}")
        kartu(i, f"<b>Rumus utama</b><br>{MATERI[SUB[i]][1].replace('<', '&lt;')}")
        kartu(i, f"<b>Catatan tambahan</b><br>{MATERI[SUB[i]][2]}")

        with st.container(border=True):
            st.subheader("🕹️ Coba sendiri")
            coba(i)

    # -----------------------------------------------------
    # KENALI RUMUS
    # -----------------------------------------------------

    elif p == "Rumus":
        st.title("📐 Kenali Rumus")
        st.caption("Pelajari rumus penting dari empat jenis transformasi geometri.")
        for i, subjek in enumerate(SUB):
            isi = MATERI[subjek][1].replace("<", "&lt;").replace(" · ", "<br>")
            kartu(i, f"<b>{IKON[i]} {subjek}</b><br>{isi}")
        st.button(
            "🎯 Uji ingatanmu di Latihan",
            type="primary",
            on_click=go,
            args=("Latihan",),
            use_container_width=True,
        )

    # -----------------------------------------------------
    # LATIHAN
    # -----------------------------------------------------

    elif p == "Latihan":
        st.title(f"🎯 Coba Latihan  ·  ⭐ {ss.bintang}")
        soal_tersedia = [n for n in range(24) if n not in ss.kuis]
        if not soal_tersedia:
            soal_tersedia = list(range(24))
        if ss.lat not in soal_tersedia:
            ss.lat = random.choice(soal_tersedia)

        st.progress(min(ss.bintang, 10) / 10, f"Target 10 bintang: {ss.bintang} terkumpul")
        with st.container(border=True):
            st.caption(f"{IKON[ss.lat // 6]} {SUB[ss.lat // 6]} · {TINGKAT[(ss.lat % 6) // 2]}")
            tanya(ss.lat, f"lat{ss.ke}-{ss.lat}")

        pilihan_lain = [n for n in soal_tersedia if n != ss.lat]
        if st.button("Soal lain ➡️", use_container_width=True):
            if pilihan_lain:
                ss.lat = random.choice(pilihan_lain)
            st.rerun()

    # -----------------------------------------------------
    # KUIS
    # -----------------------------------------------------

    elif p == "Kuis":
        st.title("📝 Kuis 12 Soal")
        st.caption("Jawab seluruh soal untuk melihat hasil dan rekomendasi belajarmu.")

        jawaban = []
        progress_area = st.empty()

        for nomor, n in enumerate(ss.kuis, 1):
            with st.container(border=True):
                st.caption(f"Soal {nomor} · {IKON[n // 6]} {SUB[n // 6]}")
                jawaban.append(
                    st.radio(
                        SOAL[n][0],
                        ss.opsi[n],
                        index=None,
                        key=f"kuis_{ss.ke}_{nomor}_{n}",
                    )
                )

        terjawab = 12 - jawaban.count(None)
        progress_area.progress(terjawab / 12, f"{terjawab} dari 12 soal terjawab")

        if st.button("Kirim Jawaban ✅", type="primary", use_container_width=True):
            if not ss.kode:
                st.warning("Isi kode atau inisial siswa terlebih dahulu melalui menu Profil.")
            elif terjawab < 12:
                st.warning("Masih ada soal yang belum dijawab.")
            else:
                benar = [0] * 4
                for n, jawaban_siswa in zip(ss.kuis, jawaban):
                    benar[n // 6] += jawaban_siswa == SOAL[n][1][0]

                skor = {
                    f"Skor_{subjek}": round(jumlah_benar / 3 * 100)
                    for subjek, jumlah_benar in zip(SUB, benar)
                }
                data_model = pd.DataFrame([skor])
                level = MODEL.predict(data_model)[0]
                probabilitas = dict(zip(MODEL.classes_, MODEL.predict_proba(data_model)[0]))

                ss.hasil = {
                    "skor": list(skor.values()),
                    "benar": sum(benar),
                    "level": level,
                    "prob": probabilitas,
                    "waktu": int(time.time() - ss.mulai),
                }
                terkirim()

    # -----------------------------------------------------
    # HASIL
    # -----------------------------------------------------

    elif p == "Hasil":
        if ss.hasil is None:
            st.info("Kerjakan kuis terlebih dahulu untuk melihat hasil.")
            st.button("Mulai Kuis 📝", type="primary", on_click=go, args=("Kuis",))
        else:
            hasil = ss.hasil
            nilai_akhir = round(hasil["benar"] / 12 * 100)

            st.markdown(
                f"""
                <div class="hero-home" style="text-align:center;">
                    <div style="font-size:3.8rem;">🏆</div>
                    <div class="hero-title" style="font-size:2.6rem;">Level {str(hasil['level']).title()}</div>
                    <div class="hero-subtitle">Nilai {nilai_akhir} · {hasil['benar']} dari 12 jawaban benar</div>
                    <div class="hero-description">Terus tingkatkan kemampuanmu. Kamu hebat!</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.container(border=True):
                st.subheader("📊 Nilai Setiap Materi")
                for subjek, ikon, skor in zip(SUB, IKON, hasil["skor"]):
                    st.progress(skor / 100, f"{ikon} {subjek}: {skor}")

            st.caption(
                f"Waktu pengerjaan: {hasil['waktu']} detik · "
                + ", ".join(f"{nama}: {nilai:.0%}" for nama, nilai in hasil["prob"].items())
            )

            st.subheader("🌳 Mengapa kamu mendapatkan level tersebut?")
            pohon = MODEL.tree_
            node = 0
            while pohon.children_left[node] != -1:
                indeks_fitur = pohon.feature[node]
                batas = pohon.threshold[node]
                nilai_fitur = hasil["skor"][indeks_fitur]
                ya = nilai_fitur <= batas
                st.write(
                    f"Apakah skor {SUB[indeks_fitur]} ≤ {batas:g}? "
                    f"Skormu {nilai_fitur}, jadi **{'ya' if ya else 'tidak'}**."
                )
                node = pohon.children_left[node] if ya else pohon.children_right[node]

            st.success(f"Kesimpulan level: **{hasil['level']}**")
            st.button("💡 Lihat Rekomendasi Belajar", type="primary", on_click=go, args=("Rekomendasi",))

    # -----------------------------------------------------
    # REKOMENDASI
    # -----------------------------------------------------

    elif p == "Rekomendasi":
        if ss.hasil is None:
            st.info("Selesaikan kuis terlebih dahulu agar rekomendasi belajarmu sesuai hasil.")
            st.button("Mulai Kuis 📝", type="primary", on_click=go, args=("Kuis",))
        else:
            level = ss.hasil["level"]
            daftar_level = ["rendah", "sedang", "tinggi"]
            tingkat_index = daftar_level.index(level)
            st.title(f"💡 Rekomendasi Belajar · Level {level}")

            st.write(
                "Materi diurutkan berdasarkan nilai terendah agar kamu dapat "
                "memprioritaskan bagian yang masih perlu dipelajari."
            )

            for indeks in sorted(range(4), key=lambda x: ss.hasil["skor"][x]):
                st.header(f"{IKON[indeks]} {SUB[indeks]}")
                st.write(MATERI[SUB[indeks]][tingkat_index])

                if tingkat_index == 0:
                    st.info(MATERI[SUB[indeks]][1])

                calon_soal = [
                    n for n in (indeks * 6 + tingkat_index * 2, indeks * 6 + tingkat_index * 2 + 1)
                    if n not in ss.kuis
                ]
                if not calon_soal:
                    calon_soal = [indeks * 6 + tingkat_index * 2]

                nomor_soal = calon_soal[0]
                st.caption(f"Latihan tingkat {TINGKAT[tingkat_index]}")
                with st.container(border=True):
                    tanya(nomor_soal, f"rek{ss.ke}-{nomor_soal}")

            if tingkat_index == 0:
                st.info("Setelah mempelajari rekomendasi, coba ulangi kuis untuk mengukur perkembanganmu.")

            if st.button("🔁 Ulangi Kuis", use_container_width=True):
                kuis_baru()
                go("Kuis")
                st.rerun()

    # Tombol kembali di bagian bawah halaman selain Beranda.
    if p != "Beranda":
        st.divider()
        st.button("🏠 Kembali ke Beranda", on_click=go, args=("Beranda",), use_container_width=True)
