"""Synthetic labels only (fictional products and lots), so no real data is used."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent.parent / "samples"


def label(name, ndc, lot, exp, path, blur=0.0, angle=0):
    img = Image.new("RGB", (900, 500), "white")
    d = ImageDraw.Draw(img)
    big, mid = ImageFont.load_default(size=56), ImageFont.load_default(size=40)
    d.text((40, 40), name, fill="black", font=big)
    d.text((40, 160), f"NDC {ndc}", fill="black", font=mid)
    d.text((40, 260), f"LOT {lot}", fill="black", font=mid)
    d.text((40, 330), f"EXP {exp}", fill="black", font=mid)
    d.text((40, 430), "SYNTHETIC DEMO LABEL - NOT A REAL PRODUCT", fill="red",
           font=ImageFont.load_default(size=24))
    img.rotate(angle, fillcolor="gray").filter(ImageFilter.GaussianBlur(blur)).save(path)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    label("Examplol 200 mg", "00000-0001", "DEMO4821", "08/2027", OUT / "clear.png")
    label("Examplol 200 mg", "00000-0001", "DEMO4821", "08/2027", OUT / "tilted.png", angle=7)
    label("Examplol 200 mg", "00000-0001", "DEMO4821", "08/2027", OUT / "blurred.png", blur=7)
    print("wrote", OUT)
