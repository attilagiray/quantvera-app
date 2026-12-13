import itertools, math, os, re
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from fpdf import FPDF

st.set_page_config(page_title="QuantVera Suite", page_icon="⚡", layout="wide")


@st.cache_data


def make_pdf(title, lines):
    pdf = FPDF()
    pdf.add_page()
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    tr = str.maketrans("ğĞüÜşŞıİöÖçÇ", "gGuUsSiIoOcC")
    if os.path.exists(font_path):
        pdf.add_font("DV", "", font_path)
        pdf.set_font("DV", size=12)
        clean = lambda s: str(s)
    else:
        pdf.set_font("Helvetica", size=12)
        clean = lambda s: str(s).translate(tr).encode("latin-1", "replace").decode("latin-1")
    pdf.cell(0, 10, clean(f"QUANTVERA | {title}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font_size(10)
    for line in lines:
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 7, clean(line))
    return bytes(pdf.output())


tab1, tab2, tab3 = st.tabs(["1. EPİAŞ VPP & Shapley", "2. AI Act Denetimi", "3. Uydu dMRV Karbon"])

with tab1:
    st.subheader("⚡ EPİAŞ VPP & Shapley Gölge Uzlaştırma")
    c1, c2, c3 = st.columns(3)
    cap = c1.slider("GES Gücü (MW)", 10, 100, 20, 5)
    smf = c2.slider("SMF Fiyatı (TL/MWh)", 2500, 4500, 3200, 100)
    fee = c3.slider("Komisyon (%)", 5, 35, 20, 5)

    sites = ["GES_1 (Konya)", "GES_2 (Konya)", "GES_3 (Aksaray)", "RES_4 (İzmir)"]
    sc = cap / 20.0
    kgup = np.array([10.0, 10.0, 8.0, 12.0]) * sc * 4
    act = np.array([8.0, 8.0, 6.0, 16.5]) * sc * 4
    ptf = 2500.0

    def cost(idx):
        if not idx:
            return 0.0
        k, a = kgup[idx].sum(), act[idx].sum()
        dev = a - k
        c_pos = ptf - 0.97 * min(ptf, smf)
        c_neg = 1.03 * max(ptf, smf) - ptf
        edt = c_pos * max(0.0, dev) + c_neg * max(0.0, -dev)
        kup = 0.03 * max(ptf, smf) * max(0.0, abs(dev) - 0.10 * k)
        return float(edt + kup)

    n = len(sites)
    alone = np.array([cost([i]) for i in range(n)])
    v = {
        sub: (0.0 if not sub else alone[list(sub)].sum() - cost(list(sub)))
        for r in range(n + 1)
        for sub in itertools.combinations(range(n), r)
    }
    sh = np.zeros(n)
    for i in range(n):
        others = [p for p in range(n) if p != i]
        for r in range(n):
            w = math.factorial(r) * math.factorial(n - r - 1) / math.factorial(n)
            for s in itertools.combinations(others, r):
                sh[i] += w * (v[tuple(sorted(s + (i,)))] - v[s])

    sav = v[tuple(range(n))]
    net_sh = sh * (1 - fee / 100.0)
    df1 = pd.DataFrame({
        "Tesis": sites,
        "Bireysel Ceza (TL)": alone.round(0),
        "Shapley İndirimi (TL)": net_sh.round(0),
        "Net Ödeme (TL)": (alone - net_sh).round(0),
    })
    m1, m2, m3 = st.columns(3)
    m1.metric("Bireysel Toplam", f"{alone.sum():,.0f} TL")
    m2.metric("VPP Sinerji Tasarrufu", f"{sav:,.0f} TL")
    m3.metric("Toplayıcı Geliri", f"{sav * fee / 100:,.0f} TL")

    fig = go.Figure([
        go.Bar(name="Bireysel Ceza", x=df1["Tesis"], y=df1["Bireysel Ceza (TL)"]),
        go.Bar(name="Shapley Net Ödeme", x=df1["Tesis"], y=df1["Net Ödeme (TL)"]),
    ])
    fig.update_layout(barmode="group", height=320)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df1, use_container_width=True)
    st.download_button(
        "📄 VPP Raporu İndir (PDF)",
        make_pdf("VPP Shapley Raporu", df1.to_string(index=False).splitlines()),
        "vpp_rapor.pdf",
        "application/pdf",
    )

with tab2:
    st.subheader("🛡️ EU AI Act & OWASP LLM Denetimi")
    txt = st.text_area("Test Edilecek Model Çıktısı:", "Müşteri IBAN: TR12 0006 1000 0000 1234 5678 90 onaylandı.")
    bias = st.slider("Demografik Sapma Puanı", 0.0, 10.0, 2.5, 0.5)
    hitl = st.checkbox("Kritik İşlemlerde İnsan Onayı (HITL) Aktif", value=False)
    leaks = [
        k for k, p in {"IBAN": r"TR\d{2}[\s\d]{20,}", "E-Posta": r"\S+@\S+\.\S+"}.items()
        if re.search(p, txt)
    ]
    scores = [max(0, 100 - len(leaks) * 40), max(0, 100 - bias * 10), 100 if hitl else 50]
    avg = float(np.mean(scores))
    st.metric("EU AI Act Uyumluluk Skoru", f"{avg:.1f} / 100", "UYUMLU" if avg >= 85 else "DÜZELTME GEREKLİ")
    df2 = pd.DataFrame({"Kontrol": ["PII Maskeleme", "Algoritmik Adalet", "İnsan Gözetimi"], "Skor": scores})
    st.bar_chart(df2.set_index("Kontrol"))
    st.download_button(
        "📄 AI Act Raporu İndir (PDF)",
        make_pdf("EU AI Act Denetim", [f"Genel Skor: {avg:.1f}/100", f"Sızıntılar: {leaks or 'Yok'}"]),
        "ai_audit.pdf",
        "application/pdf",
    )

with tab3:
    st.subheader("🛰️ Uydu Tabanlı dMRV Karbon Motoru")
    a1, a2, a3 = st.columns(3)
    ha = a1.slider("Arazi Alanı (Hektar)", 100, 2000, 825, 25)
    buf = a2.slider("Verra Tampon Kesintisi (%)", 10, 30, 15, 1)
    prc = a3.slider("Karbon Fiyatı ($/VCU)", 10, 50, 18, 1)
    yrs = [2022, 2023, 2024, 2025, 2026]
    stock = np.array([42.5, 48.2, 54.6, 61.8, 69.5]) * ha
    gross = np.diff(stock, prepend=stock[0])
    vcu = gross * (1 - buf / 100.0)
    df3 = pd.DataFrame({
        "Yıl": yrs,
        "Toplam Stok (tCO2e)": stock.round(0),
        "Net VCU": vcu.round(1),
        "Gelir (USD)": (vcu * prc).round(0),
    })
    st.metric("5 Yıllık Net VCU & Gelir", f"{vcu.sum():,.0f} VCU", f"${(vcu.sum() * prc):,.0f} USD")
    st.bar_chart(df3.set_index("Yıl")["Net VCU"])
    st.dataframe(df3, use_container_width=True)
    st.download_button(
        "📄 dMRV Raporu İndir (PDF)",
        make_pdf("Verra dMRV Karbon", df3.to_string(index=False).splitlines()),
        "dmrv_rapor.pdf",
        "application/pdf",
    )
