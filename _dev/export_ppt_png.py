# -*- coding: utf-8 -*-
"""Ekspor slide PPTX ke PNG untuk verifikasi tampilan (PowerPoint COM)."""
import os
import sys

import win32com.client

PPT = os.path.abspath(os.path.join("PROJEK", "presentasi", "230411100098_Muhammad Azhari_NTP.pptx"))
OUT = os.path.abspath(os.path.join("PROJEK", "presentasi", "_preview"))
os.makedirs(OUT, exist_ok=True)

app = win32com.client.Dispatch("PowerPoint.Application")
pres = app.Presentations.Open(PPT, WithWindow=False, ReadOnly=True)
for i, slide in enumerate(pres.Slides, start=1):
    f = os.path.join(OUT, f"slide{i:02d}.png")
    slide.Export(f, "PNG", 1400, 788)
pdf = os.path.join(os.path.dirname(PPT), "230411100098_Muhammad Azhari_NTP.pdf")
pres.SaveAs(pdf, 32)  # 32 = ppSaveAsPDF
print("PDF ->", pdf)
pres.Close()
app.Quit()
print("SELESAI ->", OUT)
