 import itertools, math, os, re
from datetime import datetime
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from fpdf import FPDF

st.set_page_config(page_title="QuantVera Suite", page_icon="⚡", layout="wide")


def fmt_tr(val, decimals=0):
    s = f"{float(val):,.{decimals}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


@st.cache_data
def make_pdf(title, subtitle, metrics, headers, rows, total_row=None, notes=None, col_widths=None):
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    reg_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    tr = str.maketrans("ğĞüÜşŞıİöÖçÇ", "gGuUsSiIoOcC")

    if os.path.exists(reg_path):
        pdf.add_font("DV", "", reg_path)
        pdf.add_font("DV", "B", bold_path if os.path.exists(bold_path) else reg_path)
        font_name = "DV"
        clean = lambda s: str(s)
    else:
        font_name = "Helvetica"
        clean = lambda s: str(s).translate(tr).encode("latin-1", "replace").decode("latin-1")

    usable_w = 180.0

    # Kurumsal ust baslik bandi
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(15, 15, usable_w, 24, style="F")
    pdf.set_xy(20, 18.5)
    pdf.set_font(font_name, "B", 13)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(125, 7, clean(f"QUANTVERA | {title}"), align="L")

    pdf.set_xy(145, 18.5)
    pdf.set_font(font_name, "", 9)
    pdf.set_text_color(203, 213, 225)
    pdf.cell(45, 7, clean(f"Tarih: {datetime.now().strftime('%d.%m.%Y')}"), align="R")

    pdf.set_xy(20, 27.5)
    pdf.set_font(font_name, "", 9)
    pdf.set_text_color(226, 232, 240)
    pdf.cell(170, 6, clean(subtitle), align="L")

    # Ozet metrik kartlari
    pdf.set_xy(15, 45)
    if metrics:
        y_top = pdf.get_y()
        gap = 4.0
        card_w = (usable_w - gap * (len(metrics) - 1)) / len(metrics)
        card_h = 18.0
        for idx, (label, val) in enumerate(metrics):
            x = 15.0 + idx * (card_w + gap)
            pdf.set_fill_color(241, 245, 249)
            pdf.set_draw_color(203, 213, 225)
            pdf.rect(x, y_top, card_w, card_h, style="DF")
            pdf.set_xy(x + 3, y_top + 2.5)
            pdf.set_font(font_name, "", 8)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(card_w - 6, 5, clean(label), align="L")
            pdf.set_xy(x + 3, y_top + 9.0)
            pdf.set_font(font_name, "B", 9.5)
            pdf.set_text_color(15, 23, 42)
            pdf.cell(card_w - 6, 6, clean(val), align="L")
        pdf.set_xy(15, y_top + card_h + 8)

    # Kenarlikli kurumsal tablo
    widths = list(col_widths) if col_widths else [usable_w / len(headers)] * len(headers)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_line_width(0.3)

    # Tablo baslik satiri
    pdf.set_fill_color(30, 41, 59)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font(font_name, "B", 8.5)
    for idx, (h_text, w) in enumerate(zip(headers, widths)):
        align = "L" if idx == 0 else "R"
        pdf.cell(w, 9, clean(h_text), border=1, align=align, fill=True)
    pdf.ln(9)

    # Veri satirlari
    pdf.set_font(font_name, "", 9)
    pdf.set_text_color(15, 23, 42)
    for r_idx, row in enumerate(rows):
        fill_rgb = (248, 250, 252) if r_idx % 2 == 1 else (255, 255, 255)
        pdf.set_fill_color(*fill_rgb)
        for c_idx, (val, w) in enumerate(zip(row, widths)):
            align = "L" if c_idx == 0 else "R"
            pdf.cell(w, 8, clean(val), border=1, align=align, fill=True)
        pdf.ln(8)

    # Toplam / Ozet satiri
    if total_row:
        pdf.set_fill_color(226, 232, 240)
        pdf.set_font(font_name, "B", 9)
        pdf.set_text_color(15, 23, 42)
        for c_idx, (val, w) in enumerate(zip(total_row, widths)):
            align = "L" if c_idx == 0 else "R"
            pdf.cell(w, 9, clean(val), border=1, align=align, fill=True)
        pdf.ln(9)

    # Rapor notlari ve parametreler
    if notes:
        pdf.ln(6)
        pdf.set_font(font_name, "B", 9)
        pdf.set_text_color(30, 41, 59)
        pdf.cell(0, 6, clean("Rapor Parametreleri ve Notlar"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_name, "", 8.5)
        pdf.set_text_color(71, 85, 105)
        for note in notes:
            pdf.set_x(15)
            pdf.multi_cell(usable_w, 5.5, clean(f"- {note}"))

    # Alt bilgi cizgisi
    pdf.ln(6)
    pdf.set_draw_color(226, 232, 240)
    y_foot = pdf.get_y()
    pdf.line(15, y_foot, 195, y_foot)
    pdf.ln(2)
    pdf.set_font(font_name, "", 7.5)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 5, clean("QuantVera Suite | Kurumsal Gölge Uzlaştırma ve Denetim Raporu"), align="L")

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
    alone_r = np.round(alone)
    net_sh_r = np.round(net_sh)
    net_pay_r = alone_r - net_sh_r

    df1 = pd.DataFrame({
        "Tesis": sites,
        "Bireysel Ceza (TL)": alone_r,
        "Shapley İndirimi (TL)": net_sh_r,
        "Net Ödeme (TL)": net_pay_r,
    })
    m1, m2, m3 = st.columns(3)
    m1.metric("Bireysel Toplam", f"{fmt_tr(alone_r.sum())} TL")
    m2.metric("VPP Sinerji Tasarrufu", f"{fmt_tr(sav)} TL")
    m3.metric("Toplayıcı Geliri", f"{fmt_tr(sav * fee / 100)} TL")

    fig = go.Figure([
        go.Bar(name="Bireysel Ceza", x=df1["Tesis"], y=df1["Bireysel Ceza (TL)"]),
        go.Bar(name="Shapley Net Ödeme", x=df1["Tesis"], y=df1["Net Ödeme (TL)"]),
    ])
    fig.update_layout(barmode="group", height=320)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df1, use_container_width=True)

    vpp_pdf = make_pdf(
        title="VPP Shapley Uzlaştırma Raporu",
        subtitle="EPİAŞ Dengesizlik Havuzu ve Koalisyonel Adil Dağıtım Özeti",
        metrics=[
            ("Bireysel Toplam Ceza", f"{fmt_tr(alone_r.sum())} TL"),
            ("VPP Sinerji Tasarrufu", f"{fmt_tr(sav)} TL"),
            ("Toplayıcı Geliri", f"{fmt_tr(sav * fee / 100)} TL"),
        ],
        headers=["Tesis", "Bireysel Ceza (TL)", "Shapley İndirimi (TL)", "Net Ödeme (TL)"],
        rows=[
            [sites[i], fmt_tr(alone_r[i]), fmt_tr(net_sh_r[i]), fmt_tr(net_pay_r[i])]
            for i in range(n)
        ],
        total_row=[
            "TOPLAM",
            fmt_tr(alone_r.sum()),
            fmt_tr(net_sh_r.sum()),
            fmt_tr(net_pay_r.sum()),
        ],
        notes=[
            f"Senaryo Parametreleri: GES Gücü {cap} MW | PTF 2.500 TL/MWh | SMF {fmt_tr(smf)} TL/MWh | Komisyon %{fee}",
            "Negatif Net Ödeme değeri, portföyü dengeleyen tesisin hak ettiği net primi ifade eder.",
        ],
        col_widths=(50, 43, 45, 42),
    )
    st.download_button("📄 VPP Raporu İndir (PDF)", vpp_pdf, "vpp_rapor.pdf", "application/pdf")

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
    status = "UYUMLU" if avg >= 85 else "DÜZELTME GEREKLİ"

    st.metric("EU AI Act Uyumluluk Skoru", f"{fmt_tr(avg, 1)} / 100", status)
    df2 = pd.DataFrame({"Kontrol": ["PII Maskeleme", "Algoritmik Adalet", "İnsan Gözetimi"], "Skor": scores})
    st.bar_chart(df2.set_index("Kontrol"))

    ai_pdf = make_pdf(
        title="EU AI Act Denetim Raporu",
        subtitle="OWASP LLM Güvenlik, Kişisel Veri Sızıntısı ve Uyumluluk Değerlendirmesi",
        metrics=[
            ("Genel Uyumluluk Skoru", f"{fmt_tr(avg, 1)} / 100"),
            ("Denetim Durumu", status),
            ("Veri Sızıntısı Bulgusu", f"{len(leaks)} adet" if leaks else "Temiz"),
        ],
        headers=["Denetim Kriteri", "Skor (/100)", "Değerlendirme"],
        rows=[
            ["PII Maskeleme", fmt_tr(scores[0], 1), "Riskli" if leaks else "Uygun"],
            ["Algoritmik Adalet", fmt_tr(scores[1], 1), "Uygun" if scores[1] >= 80 else "İyileştirme Gerekli"],
            ["İnsan Gözetimi (HITL)", fmt_tr(scores[2], 1), "Aktif" if hitl else "Pasif"],
        ],
        total_row=["GENEL ORTALAMA", fmt_tr(avg, 1), status],
        notes=[
            f"Demografik Sapma Puanı: {fmt_tr(bias, 1)} / 10 | İnsan Onayı (HITL): {'Aktif' if hitl else 'Pasif'}",
            f"Tespit Edilen Sızıntı Türleri: {', '.join(leaks) if leaks else 'Tespit edilmedi'}",
            "Uyumluluk barajı 85,0 puan ve üzeri olarak uygulanmaktadır.",
        ],
        col_widths=(78, 42, 60),
    )
    st.download_button("📄 AI Act Raporu İndir (PDF)", ai_pdf, "ai_audit.pdf", "application/pdf")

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

    stock_r = np.round(stock)
    vcu_r = np.round(vcu, 1)
    rev_r = np.round(vcu * prc)

    df3 = pd.DataFrame({
        "Yıl": yrs,
        "Toplam Stok (tCO2e)": stock_r,
        "Net VCU": vcu_r,
        "Gelir (USD)": rev_r,
    })
    st.metric("5 Yıllık Net VCU & Gelir", f"{fmt_tr(vcu_r.sum(), 1)} VCU", f"${fmt_tr(rev_r.sum())} USD")
    st.bar_chart(df3.set_index("Yıl")["Net VCU"])
    st.dataframe(df3, use_container_width=True)

    dmrv_pdf = make_pdf(
        title="Verra dMRV Karbon Raporu",
        subtitle="Uydu Destekli 5 Yıllık Biyokütle Stok ve Net VCU Gelir Projeksiyonu",
        metrics=[
            ("Arazi ve Tampon", f"{fmt_tr(ha)} ha | %{buf}"),
            ("5 Yıllık Net VCU", f"{fmt_tr(vcu_r.sum(), 1)} VCU"),
            ("Toplam Karbon Geliri", f"${fmt_tr(rev_r.sum())} USD"),
        ],
        headers=["Yıl", "Toplam Stok (tCO2e)", "Net VCU", "Gelir (USD)"],
        rows=[
            [str(yrs[i]), fmt_tr(stock_r[i]), fmt_tr(vcu_r[i], 1), f"${fmt_tr(rev_r[i])}"]
            for i in range(len(yrs))
        ],
        total_row=[
            "5 YILLIK TOPLAM",
            fmt_tr(stock_r[-1]),
            fmt_tr(vcu_r.sum(), 1),
            f"${fmt_tr(rev_r.sum())}",
        ],
        notes=[
            f"Proje Parametreleri: Alan {fmt_tr(ha)} Hektar | Verra Tampon Kesintisi %{buf} | Birim Fiyat ${prc}/VCU",
            "Toplam Stok satırındaki 5 yıllık özet değer, dönem sonu (2026) kümülatif karbon stoğunu gösterir.",
        ],
        col_widths=(38, 52, 44, 46),
    )
    st.download_button("📄 dMRV Raporu İndir (PDF)", dmrv_pdf, "dmrv_rapor.pdf", "application/pdf")
       
