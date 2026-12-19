import io
import time
import random

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from algoritma import (
    load_data,
    knapsack_rekursif,
    knapsack_iteratif_detail,
)

MAX_N_REKURSIF = 20
TEAL, ORANGE = "#0F766E", "#E4572E"

st.set_page_config(page_title="Knapsack Wisata", page_icon="🧭", layout="wide")
st.markdown(
    f"""
<style>
.block-container {{padding-top: 1.5rem; max-width: 1400px;}}
header[data-testid="stHeader"] {{background: transparent;}}
.hero {{background: linear-gradient(120deg,{TEAL},#115E59 60%,#134E4A); color:#fff;
  padding: 22px 28px; border-radius: 18px; margin-bottom: 18px;}}
.hero h1 {{margin:0; font-size: 1.7rem; color:#fff;}}
.hero p {{margin:4px 0 0; opacity:.85;}}
div[data-testid="stVerticalBlockBorderWrapper"] {{background:#fff; border-radius:16px;
  box-shadow: 0 1px 6px rgba(0,0,0,.06);}}
.kpi {{background:#fff; border-radius:16px; padding:14px 18px;
  box-shadow: 0 1px 6px rgba(0,0,0,.06); border-left:6px solid {TEAL};}}
.kpi.o {{border-left-color:{ORANGE};}} .kpi.g {{border-left-color:#6B7280;}}
.kpi small {{color:#6B7280; text-transform:uppercase; letter-spacing:.05em; font-size:.7rem;}}
.kpi div {{font-size:1.5rem; font-weight:700; color:#1F2937;}}
.chip {{display:inline-block; background:#E6F2F0; color:{TEAL}; padding:4px 12px;
  border-radius:999px; margin:0 6px 6px 0; font-size:.82rem; font-weight:600;}}
</style>
<div class="hero"><h1>🧭 Knapsack Wisata: Iteratif vs Rekursif</h1>
<p>Memilih destinasi dengan total rating maksimum dalam batas waktu satu hari
(0/1 Knapsack) dan membandingkan running time kedua algoritma.</p></div>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def buat_pool(n_max, seed=42):
    nama, w, v = load_data()
    rng = random.Random(seed)

    nama, w, v = list(nama), list(w), list(v)
    asli = len(w)

    while len(w) < n_max:
        k = rng.randrange(asli)
        nama.append(nama[k])
        w.append(w[k])
        v.append(v[k])

    return nama, w, v


def ukur(fn, min_total=0.02, max_ulang=20):
    total, k, hasil = 0.0, 0, None
    while k < max_ulang and (total < min_total or k == 0):
        t = time.perf_counter()
        hasil = fn()
        total += time.perf_counter() - t
        k += 1
    return hasil, total / k


def fmt(ms):
    if ms is None or pd.isna(ms):
        return "-"
    return f"{ms:.3f} ms" if ms < 1000 else f"{ms / 1000:.2f} s"


with st.container(border=True):
    c1, c2, c3 = st.columns([1.3, 1, 1.3])
    pilihan = c1.radio("Algoritma", ["Iteratif", "Rekursif", "Keduanya"], index=2, horizontal=True)
    W = c2.number_input("Batas waktu W (menit)", 60, 2000, 480, step=60)
    skenario = c3.selectbox(
        "Skenario data",
        ["Data asli", "Terbaik (semua item > W)", "Terburuk (semua item muat)"],
    )
    d1, d2, d3, d4, d5 = st.columns([1, 1, 1, 1.2, 1])
    n_awal = d1.number_input("n awal", 1, 100000, 1)
    n_akhir = d2.number_input("n akhir", 1, 100000, 25)
    n_step = d3.number_input("Step", 1, 50000, 1)
    log_y = d4.toggle("Sumbu Y skala log", value=True)
    jalan = d5.button("▶ Jalankan", type="primary", use_container_width=True)

if jalan:
    if n_awal > n_akhir:
        st.error("n awal harus <= n akhir.")
        st.stop()

    ukuran = list(range(int(n_awal), int(n_akhir) + 1, int(n_step)))
    if ukuran[-1] != int(n_akhir):
        ukuran.append(int(n_akhir))

    pakai_it = pilihan != "Rekursif"
    pakai_rek = pilihan != "Iteratif"

    if pakai_it and max(ukuran) * (int(W) + 1) > 8_000_000:
        st.warning("Kombinasi n dan W cukup besar untuk tabel DP; disarankan memperbesar Step atau menurunkan W agar tidak lambat.")

    nama_all, w_all, v_all = buat_pool(max(ukuran))
    if skenario.startswith("Terbaik"):
        w_all = [int(W) + 1] * len(w_all)
    elif skenario.startswith("Terburuk"):
        w_all = [1] * len(w_all)

    baris = []
    bar = st.progress(0.0, text="Mengukur...")
    for i, n in enumerate(ukuran):
        w, v = w_all[:n], v_all[:n]
        r = {"n": n, "Iteratif (ms)": None, "Rekursif (ms)": None, "Rating": None}
        nilai_maks = None

        if pakai_it:
            h_it, t_it = ukur(lambda: knapsack_iteratif_detail(w, v, int(W))[0])
            r["Iteratif (ms)"] = t_it * 1000
            nilai_maks = h_it

        if pakai_rek and n <= MAX_N_REKURSIF:
            h_rek, t_rek = ukur(lambda: knapsack_rekursif(w, v, 0, int(W)), max_ulang=3)
            r["Rekursif (ms)"] = t_rek * 1000
            if nilai_maks is None:
                nilai_maks = h_rek

        if nilai_maks is not None:
            r["Rating"] = nilai_maks / 10

        baris.append(r)
        bar.progress((i + 1) / len(ukuran), text="Mengukur...")
    bar.empty()

    st.session_state["hasil"] = dict(
        df=pd.DataFrame(baris),
        W=int(W),
        pilihan=pilihan,
        skenario=skenario,
        rentang=(int(n_awal), int(n_akhir), int(n_step)),
        log=log_y,
        sintetis=max(ukuran) > 205 and skenario == "Data asli",
        nama=nama_all[: int(n_akhir)],
        weights=w_all[: int(n_akhir)],
        values=v_all[: int(n_akhir)],
    )

H = st.session_state.get("hasil")
if not H:
    st.info("Atur pengaturan di atas, lalu klik **Jalankan**.")
    st.stop()

df = H["df"]
a, b, s = H["rentang"]
st.markdown(
    f'<span class="chip">Algoritma: {H["pilihan"]}</span>'
    f'<span class="chip">W = {H["W"]} menit</span>'
    f'<span class="chip">n = {a}..{b} (step {s})</span>'
    f'<span class="chip">{H["skenario"]}</span>'
    + ('<span class="chip">Data sintetis (n &gt; 205)</span>' if H["sintetis"] else ""),
    unsafe_allow_html=True,
)
if H["pilihan"] != "Iteratif" and b > MAX_N_REKURSIF:
    st.warning(f"Rekursif dibatasi sampai n = {MAX_N_REKURSIF}; sisanya dikosongkan.")

last_it = df["Iteratif (ms)"].dropna()
last_rek = df["Rekursif (ms)"].dropna()
k1, k2, k3 = st.columns(3)
k1.markdown(
    f'<div class="kpi"><small>Iteratif (n terakhir)</small>'
    f'<div>{fmt(last_it.iloc[-1]) if len(last_it) else "-"}</div></div>',
    unsafe_allow_html=True,
)
k2.markdown(
    f'<div class="kpi o"><small>Rekursif (n terakhir)</small>'
    f'<div>{fmt(last_rek.iloc[-1]) if len(last_rek) else "-"}</div></div>',
    unsafe_allow_html=True,
)
if len(last_rek) and len(last_it) and last_it.loc[last_rek.index[-1]] > 0:
    rasio = f"{last_rek.iloc[-1] / last_it.loc[last_rek.index[-1]]:,.0f}x"
else:
    rasio = "-"
k3.markdown(
    f'<div class="kpi g"><small>Rekursif lebih lambat</small><div>{rasio}</div></div>',
    unsafe_allow_html=True,
)
st.write("")

kiri, kanan = st.columns([1.6, 1])
with kiri:
    with st.container(border=True):
        fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
        if H["pilihan"] != "Rekursif":
            ax.plot(
                df["n"],
                df["Iteratif (ms)"],
                "-o",
                color=TEAL,
                lw=2.5,
                ms=5,
                label="Iteratif (DP), O(nW)",
            )
        if H["pilihan"] != "Iteratif":
            ax.plot(
                df["n"],
                df["Rekursif (ms)"],
                "-s",
                color=ORANGE,
                lw=2.5,
                ms=5,
                label="Rekursif, O(2^n)",
            )
        if H["log"]:
            ax.set_yscale("log")
        ax.set_title(
            f"Running time vs ukuran input (W = {H['W']}, {H['skenario']})",
            fontsize=11,
            loc="left",
            weight="bold",
        )
        ax.set_xlabel("n (jumlah destinasi)")
        ax.set_ylabel("Waktu (ms)")
        ax.grid(True, alpha=0.25)
        ax.legend(frameon=False)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        fig.tight_layout()
        st.pyplot(fig)

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
        plt.close(fig)
        st.download_button(
            "⬇ Unduh grafik (PNG)",
            buf.getvalue(),
            "grafik_running_time.png",
            "image/png",
        )

with kanan:
    with st.container(border=True):
        st.markdown("**Tabel running time**")
        st.dataframe(
            df.style.format(
                {
                    "Iteratif (ms)": "{:.4f}",
                    "Rekursif (ms)": "{:.4f}",
                    "Rating": "{:.1f}",
                },
                na_rep="-",
            ),
            hide_index=True,
            height=420,
            use_container_width=True,
        )

        st.download_button(
            "⬇ Unduh tabel (CSV)",
            df.to_csv(index=False),
            "hasil_running_time.csv",
            "text/csv",
        )

    if H["skenario"] == "Data asli" and not H["sintetis"]:
        st.subheader("Rekomendasi Destinasi Wisata")

        hasil, indeks = knapsack_iteratif_detail(
            H["weights"],
            H["values"],
            H["W"],
        )

        if indeks:
            data_terpilih = pd.DataFrame(
                {
                    "Nama Destinasi": [H["nama"][i] for i in indeks],
                    "Durasi (menit)": [H["weights"][i] for i in indeks],
                    "Rating": [H["values"][i] / 10 for i in indeks],
                }
            )

            st.dataframe(
                data_terpilih,
                hide_index=True,
                use_container_width=True,
            )

            st.metric(
                "Total Durasi",
                f"{data_terpilih['Durasi (menit)'].sum()} menit",
            )

            st.metric(
                "Total Rating",
                f"{hasil / 10:.1f}",
            )
        else:
            st.info("Tidak ada destinasi yang dapat dipilih.")