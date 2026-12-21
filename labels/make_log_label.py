"""A5 label with a QR code to the Farm Log form forwarding page (/log/)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_labels as ml
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.colors import black

URL = "https://carissageronimo.github.io/farm-plots/log/"
W, H = ml.W, ml.H


def fit(text, size, maxw):
    while pdfmetrics.stringWidth(text, "ArchivoBlack", size) > maxw:
        size -= 0.5
    return size


def draw(c, color):
    # Reuse the plot-label frame and header, then paint over the left area.
    m = 6 * mm
    inner_l, inner_r = m + 7 * mm, W - m - 7 * mm
    inner_t, inner_b = H - m - 6 * mm, m + 6 * mm
    logo_h = 22 * mm
    name = "Essentialist Vegetable Farm"
    logo_w = logo_h * ml.LOGO_RATIO
    size = fit(name, 26, inner_r - (inner_l + logo_w + 5 * mm))
    if color:
        band_bot = inner_t - logo_h - 4 * mm
        c.setFillColor(ml.BROWN); c.rect(m, band_bot, W - 2 * m, H - m - band_bot, stroke=0, fill=1)
        c.drawImage(ml.LOGO_CREAM, inner_l, inner_t - logo_h, logo_w, logo_h, mask="auto")
        c.setFillColor(ml.CREAM); c.setFont("ArchivoBlack", size)
        c.drawString(inner_l + logo_w + 5 * mm, inner_t - logo_h / 2 - size * 0.35, name)
        c.setFillColor(black); c.setStrokeColor(ml.BROWN); c.setLineWidth(3 * mm)
        c.rect(m, m, W - 2 * m, H - 2 * m); c.setStrokeColor(black)
        rule_y = band_bot
    else:
        c.setLineWidth(3 * mm); c.rect(m, m, W - 2 * m, H - 2 * m)
        c.drawImage(ml.LOGO, inner_l, inner_t - logo_h, logo_w, logo_h, mask="auto")
        c.setFont("ArchivoBlack", size)
        c.drawString(inner_l + logo_w + 5 * mm, inner_t - logo_h / 2 - size * 0.35, name)
        rule_y = inner_t - logo_h - 3 * mm
        c.setLineWidth(1.2 * mm); c.line(inner_l, rule_y, inner_r, rule_y)

    qs = 86 * mm
    qx, qy = inner_r - qs, inner_b + 7 * mm
    w = qr.QrCodeWidget(URL, barLevel="Q")
    b = w.getBounds(); bw, bh = b[2] - b[0], b[3] - b[1]
    d = Drawing(qs, qs, transform=[qs / bw, 0, 0, qs / bh, 0, 0]); d.add(w)
    renderPDF.draw(d, c, qx, qy)

    area_w = qx - inner_l - 6 * mm
    top = rule_y - 10 * mm
    t1 = "TIME LOG"; t2 = "FARM LOG"
    s = fit(t2, 90, area_w)
    c.setFont("ArchivoBlack", s)
    c.drawString(inner_l, top - s * 0.72, t1)
    c.drawString(inner_l, top - s * 0.72 - s * 0.95, t2)
    y = top - s * 0.72 - s * 0.95 - 12 * mm
    for line, sz in (("I-scan para mag-log", 15), ("ng oras at gawain.", 15),
                     ("Unahin ang Time Log.", 11), ("Plot work: Farm Log din.", 11)):
        sz = fit(line, sz, area_w)
        c.setFont("ArchivoBlack", sz); c.drawString(inner_l, y, line); y -= sz * 1.35
        if line.endswith("gawain."): y -= 3 * mm

    line = "Scan to log your work"
    sz = fit(line, 11, qs)
    c.setFont("ArchivoBlack", sz)
    c.drawString(qx + (qs - pdfmetrics.stringWidth(line, "ArchivoBlack", sz)) / 2, inner_b + 1 * mm, line)


for color, fn in ((True, "farm-log-qr-color.pdf"), (False, "farm-log-qr.pdf")):
    c = canvas.Canvas(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), pagesize=(W, H))
    draw(c, color); c.showPage(); c.save()
print("ok")
