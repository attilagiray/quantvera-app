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
    pdf.set_font(font_name)
