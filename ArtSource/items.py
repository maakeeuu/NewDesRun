"""Original inventory art for Desert Run. Run py items.py with Pillow installed."""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).parent
sheet = Image.new("RGBA", (384, 32))
colors = {}


def ramp(keys, values):
    assert len(keys) == len(values.split())
    colors.update({k: "#" + v for k, v in zip(keys, values.split())})


ramp("@01234567", "1a1621 25202b 37303a 4b4550 656472 849196 a9bbb0 d6d5aa fff3c8")
ramp("abcdefg", "3e2329 653234 8b4838 b0693f d9914c f6b960 ffda87")
ramp("ABCDEFG", "502234 7a2d34 aa3734 d74d2c f37b37 fbb544 ffe569")
ramp("pqrstuv", "122333 223f52 276284 2c92b1 56c7dc a5e8e1 eaffee")
ramp("hijklmn", "17282a 264443 396658 56866a 8eaf74 bcd686 e4edab")
ramp("HIJKLM", "221c2a 262836 363b49 4a5564 647785 929e9f")


def begin():
    global tile, d
    tile = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(tile)


def done(i):
    # A continuous one-pixel silhouette with a second ink pixel in the cast shadow.
    ink = Image.new("RGBA", (32, 32))
    outline = ImageDraw.Draw(ink)
    for y in range(32):
        for x in range(32):
            if tile.getpixel((x, y))[3]:
                outline.rectangle((x, y, x + 1, y + 2), fill=colors["@"])
                outline.line((x - 1, y, x + 1, y), fill=colors["@"])
                outline.point((x, y - 1), fill=colors["@"])
    ink.alpha_composite(tile)
    assert ink.getbbox()[0] > 0 and ink.getbbox()[2] < 32, (i, ink.getbbox())
    sheet.alpha_composite(ink, (32 * i, 0))


def box(c, x, y, x1, y1):
    d.rectangle((x, y, x1, y1), fill=colors[c])


def line(c, *p):
    d.line(p, fill=colors[c])


def poly(c, *p):
    d.polygon(p, fill=colors[c])


def oval(c, *p):
    d.ellipse(p, fill=colors[c])


def dots(c, *p):
    d.point(p, fill=colors[c])


def stamp(x, y, pattern):
    for dy, row in enumerate(pattern.strip().split()):
        for dx, c in enumerate(row):
            if c != ".":
                d.point((x + dx, y + dy), fill=colors[c])


# 0. Ribbed plastic bottle, cobalt cap, sun-faded mountain label.
begin()
poly("q", 12, 4, 19, 4, 19, 7, 23, 11, 23, 26, 21, 28, 10, 28, 8, 26, 8, 11, 12, 7)
poly("t", 13, 6, 18, 6, 18, 8, 21, 11, 21, 26, 10, 26, 9, 25, 9, 11, 13, 7)
poly("u", 13, 6, 18, 6, 18, 8, 21, 11, 9, 11)
box("s", 14, 11, 21, 25)
line("r", 20, 10, 20, 25, 17, 26)
line("v", 11, 11, 14, 8, 15, 8)
box("r", 12, 2, 19, 5)
box("s", 12, 2, 18, 3)
line("u", 12, 2, 17, 2)
line("q", 12, 5, 19, 5)
line("v", 12, 6, 17, 6)
for y in (12, 22, 25):
    line("q", 9, y, 22, y)
    line("u", 10, y + 1, 16, y + 1)
stamp(8, 14, """
 qvvvvvvvvvvv65q
 qvuuvvvvrvvv65q
 qvuvvvvrtrvv65q
 qvvvrrrtuurv65q
 qvvrvttttrrrr5q
 qvtttttttssrr5q
 qvvvvvvvvvu655q
 qqqqqqqqqqqqqqq
""")
dots("v", 10, 11, 11, 11, 10, 23, 10, 24, 11, 26, 16, 26, 13, 3)
done(0)

# 1. Crinkled foil packet of corn chips with a triangular tortilla.
begin()
poly("B", 5, 4, 26, 3, 24, 10, 26, 18, 24, 24, 26, 27, 6, 28, 7, 23, 5, 16, 7, 9)
poly("D", 6, 5, 23, 4, 22, 12, 23, 19, 21, 26, 8, 26, 8, 20, 6, 16, 8, 9)
poly("C", 16, 7, 23, 5, 22, 11, 25, 17, 21, 25, 13, 26, 11, 22)
line("F", 6, 4, 25, 3)
line("E", 6, 5, 24, 4)
line("B", 7, 7, 23, 6)
line("E", 7, 26, 24, 25)
line("F", 7, 27, 25, 26)
for x in (8, 11, 14, 17, 20, 23):
    line("B", x, 4, x, 5)
    dots("C", x, 26)
poly("G", 7, 11, 22, 8, 23, 11, 8, 15)
line("7", 8, 11, 21, 8)
line("A", 9, 15, 21, 12)
poly("A", 9, 20, 19, 13, 21, 22, 13, 23)
poly("F", 9, 19, 18, 13, 20, 21, 12, 21)
line("G", 10, 19, 18, 13, 18, 15)
line("7", 11, 18, 13, 17)
dots("d", 14, 19, 17, 17, 15, 17, 19, 20, 12, 20)
line("E", 8, 8, 9, 9)
line("F", 7, 15, 8, 18)
line("B", 8, 24, 11, 22)
dots("G", 8, 9, 9, 10, 21, 16, 22, 14, 9, 20)
done(1)

# 2. Greasy cog and threaded steel bolt.
begin()
oval("I", 3, 6, 22, 25)
for x, y in ((10, 3), (10, 22), (2, 12), (18, 12), (4, 6), (16, 6), (4, 19), (16, 19)):
    box("K", x, y, x + 4, y + 4)
    box("5", x, y, x + 3, y + 1)
    line("6", x, y, x + 2, y)
    line("J", x + 4, y + 1, x + 4, y + 4)
oval("L", 4, 6, 20, 23)
oval("5", 5, 6, 19, 21)
oval("K", 6, 7, 19, 21)
oval("3", 7, 8, 17, 19)
oval("6", 7, 9, 17, 19)
oval("I", 8, 9, 16, 18)
oval("@", 9, 10, 15, 16)
line("7", 7, 8, 10, 7)
line("L", 9, 17, 11, 18, 14, 18)
poly("@", 10, 25, 22, 13, 21, 10, 24, 7, 29, 13, 29, 17, 26, 19, 24, 19, 15, 28, 12, 28)
poly("K", 12, 25, 23, 14, 26, 17, 15, 27)
line("5", 12, 25, 23, 14)
for k in range(4):
    line("I", 13 + k * 2, 24 - k * 2, 16 + k * 2, 26 - k * 2)
    line("6", 14 + k * 2, 23 - k * 2, 16 + k * 2, 24 - k * 2)
poly("b", 20, 11, 23, 8, 29, 14, 26, 18, 20, 13)
poly("d", 20, 11, 23, 8, 28, 13, 25, 16)
line("f", 20, 11, 23, 8, 27, 12)
line("e", 22, 11, 25, 14)
dots("7", 21, 10, 24, 9, 13, 24)
done(2)

# 3. Supply crate with rough boards and steel corner guards.
begin()
poly("a", 3, 9, 9, 4, 28, 4, 28, 23, 23, 28, 3, 28)
poly("d", 3, 9, 9, 4, 28, 4, 22, 9)
line("g", 4, 9, 10, 4, 27, 4)
for x in (8, 14, 20):
    line("b", x, 8, x + 3, 5)
    line("f", x + 1, 8, x + 4, 5)
poly("b", 24, 10, 28, 6, 28, 22, 24, 26)
line("a", 26, 10, 26, 23)
line("d", 24, 11, 24, 24)
for y in (10, 15, 20):
    line("a", 24, y + 2, 28, y - 2)
    line("c", 24, y + 3, 28, y - 1)
box("a", 3, 9, 23, 27)
for x in (6, 10, 14, 18):
    box("c", x, 11, x + 2, 24)
    line("d", x, 13, x, 23)
    line("b", x + 1, 13, x + 1, 20)
poly("a", 6, 21, 18, 11, 22, 13, 9, 25, 6, 25)
poly("e", 5, 22, 18, 11, 21, 13, 8, 24)
line("g", 6, 21, 18, 11)
line("c", 8, 24, 20, 14)
for y in (9, 24):
    box("d", 3, y, 22, y + 2)
    line("f", 3, y, 22, y)
    line("c", 7, y + 2, 19, y + 2)
for x in (3, 20):
    box("e", x, 10, x + 2, 25)
    line("f", x, 11, x, 24)
    line("c", x + 2, 11, x + 2, 24)
    for y in (9, 24):
        box("K", x, y, x + 2, y + 2)
        line("5", x, y, x + 2, y)
        dots("0", x + 1, y + 1)
dots("g", 8, 10, 16, 19, 15, 20, 14, 21, 7, 23)
done(3)

# 4. Heat-sealed transparent pouch with a blue, faceted shard.
begin()
poly("K", 5, 4, 25, 3, 24, 9, 27, 25, 24, 28, 5, 28, 6, 8)
poly("5", 6, 4, 24, 4, 22, 8, 25, 26, 6, 27, 7, 8)
poly("q", 7, 9, 23, 9, 25, 25, 7, 26)
line("v", 6, 4, 24, 3)
line("C", 6, 6, 24, 5)
line("A", 6, 7, 23, 6)
line("v", 7, 9, 7, 20)
line("5", 8, 10, 8, 23)
poly("r", 11, 22, 10, 18, 18, 10, 21, 16, 19, 23, 14, 25)
poly("t", 10, 18, 18, 10, 17, 17, 12, 23)
poly("s", 12, 23, 17, 17, 20, 15, 17, 22)
poly("u", 11, 17, 18, 10, 13, 18)
line("v", 10, 18, 18, 10, 20, 14)
line("u", 10, 18, 17, 17, 21, 15)
line("u", 16, 22, 18, 20)
stamp(8, 19, """
 ............t
 ...........uvt
 vt........ustr
 tstr.....vttsr
 tsru.....tssr.
 sruvtr..vsrr..
""")
line("u", 8, 26, 24, 25)
line("v", 22, 10, 23, 16)
dots("v", 8, 12, 9, 11, 10, 10, 12, 16, 13, 20, 19, 23, 22, 15)
done(4)

# 5. Black enamel drum. Two raised hoops frame the yellow bee.
begin()
box("I", 5, 6, 26, 26)
oval("H", 5, 23, 26, 28)
box("J", 6, 7, 11, 25)
box("K", 7, 8, 8, 25)
box("H", 22, 6, 25, 26)
line("2", 25, 8, 25, 25)
oval("K", 5, 3, 26, 9)
oval("I", 6, 4, 25, 8)
line("L", 8, 4, 22, 4)
line("5", 9, 3, 16, 3)
line("M", 6, 5, 6, 6, 10, 8)
line("4", 20, 5, 23, 5)
line("J", 19, 6, 23, 6)
for y in (9, 22, 26):
    line("@", 5, y, 9, y + 1, 22, y + 1, 26, y)
    line("K", 5, y - 1, 9, y, 22, y, 26, y - 1)
    line("5", 6, y - 1, 9, y, 11, y)
    dots("K", 24, y)
box("I", 9, 11, 22, 21)
stamp(9, 11, """
 ....G....G....
 .....FGGF.....
 .GG..GFFG..GG.
 GFGG..FF..GGFG
 FEFGFGGGGFGFEF
 .EFF......FFE.
 ..F.GGGGGG.F..
 .F.F......F.F.
 ...F.FGGF.F...
 ..F........F..
 ......FF......
""")
dots("7", 11, 14, 19, 14, 15, 12)
dots("c", 6, 12, 7, 13, 25, 20, 21, 25, 9, 26)
done(5)

# 6. Dented red jerrycan with a threaded filler cap.
begin()
poly("B", 5, 10, 11, 5, 24, 5, 27, 9, 27, 26, 25, 28, 5, 28, 4, 26, 4, 12)
poly("D", 5, 10, 11, 5, 21, 5, 24, 9, 24, 26, 5, 26)
poly("E", 6, 10, 11, 5, 21, 5, 23, 9, 17, 8)
line("F", 6, 9, 11, 5, 21, 5, 22, 6)
box("D", 12, 3, 23, 6)
box("E", 13, 3, 22, 4)
line("F", 13, 3, 21, 3)
line("B", 14, 5, 21, 5)
line("A", 14, 6, 21, 6)
line("A", 4, 11, 12, 9, 23, 9, 26, 10)
box("C", 7, 12, 21, 24)
line("F", 5, 12, 5, 23)
line("E", 7, 24, 21, 24, 21, 12)
line("B", 7, 23, 7, 12, 20, 12)
for x0, x1 in ((8, 20), (20, 8)):
    line("A", x0, 14, x1, 23)
    line("E", x0, 13, x1, 22)
box("B", 12, 16, 16, 20)
box("D", 12, 16, 15, 19)
line("F", 12, 16, 15, 16)
line("F", 5, 25, 7, 26, 22, 26)
line("A", 24, 11, 24, 26)
line("C", 26, 12, 26, 25)
poly("@", 3, 6, 7, 3, 10, 6, 6, 10)
line("K", 3, 6, 7, 3, 9, 5, 5, 8)
line("5", 3, 6, 7, 3)
dots("7", 4, 5, 6, 4, 6, 13)
dots("c", 6, 23, 8, 25, 9, 25, 18, 12, 19, 13, 21, 23)
done(6)

# 7. Drop-forged combination wrench with an open jaw.
begin()
poly("K", 14, 12, 14, 7, 18, 3, 23, 3, 19, 7, 19, 10, 22, 12,
     27, 7, 27, 13, 24, 16, 19, 16, 11, 24, 11, 27, 8, 28, 5, 28, 3, 26, 3, 22, 6, 20)
poly("5", 15, 12, 15, 7, 18, 4, 21, 4, 18, 7, 18, 11, 22, 13,
     26, 9, 26, 12, 23, 15, 18, 15, 10, 23, 7, 22)
line("7", 7, 20, 15, 12, 15, 7, 18, 4, 21, 4)
line("6", 22, 13, 26, 9)
line("J", 18, 7, 18, 10, 21, 13)
line("3", 9, 21, 17, 13)
line("M", 10, 21, 17, 14)
line("v", 11, 20, 13, 18)
oval("K", 3, 20, 11, 28)
oval("5", 3, 20, 10, 27)
oval("I", 4, 21, 9, 26)
oval("@", 5, 22, 8, 25)
line("7", 3, 23, 3, 22, 5, 20, 7, 20)
dots("7", 5, 26, 6, 26, 22, 14, 19, 14, 16, 9)
dots("d", 14, 15, 16, 12, 25, 13, 24, 14, 7, 27)
done(7)

# 8. Banded stack of worn bills.
begin()
poly("h", 3, 13, 20, 5, 28, 11, 28, 18, 10, 27, 3, 21)
poly("k", 3, 13, 10, 19, 10, 26, 3, 20)
poly("j", 10, 20, 28, 11, 28, 17, 10, 26)
for y in (14, 16, 18, 20):
    line("m", 3, y, 10, y + 6)
    line("l", 10, y + 6, 28, y - 3)
    line("i", 10, y + 7, 28, y - 2)
poly("m", 3, 13, 20, 5, 28, 11, 10, 19)
poly("i", 5, 13, 20, 6, 26, 11, 10, 18)
poly("l", 7, 13, 20, 7, 24, 11, 10, 17)
oval("i", 12, 9, 19, 15)
oval("k", 14, 10, 18, 14)
line("n", 15, 10, 15, 12, 17, 13)
line("n", 4, 13, 20, 5)
poly("b", 9, 11, 13, 9, 21, 15, 21, 21, 17, 23, 17, 17)
poly("f", 9, 10, 13, 8, 21, 14, 17, 16)
poly("d", 17, 17, 21, 15, 21, 20, 17, 22)
line("7", 9, 10, 13, 8, 19, 13)
line("g", 17, 16, 21, 14)
dots("n", 6, 13, 10, 16, 21, 8, 23, 10, 26, 11)
done(8)

# 9. Portable transistor radio with analog dial and bent aerial.
begin()
line("@", 8, 13, 19, 3, 22, 3)
line("L", 7, 13, 18, 3, 21, 3)
line("7", 11, 9, 16, 4)
box("K", 18, 2, 20, 3)
line("5", 18, 2, 20, 2)
box("I", 5, 10, 25, 16)
box("3", 6, 9, 24, 10)
line("6", 7, 9, 23, 9)
box("a", 3, 13, 28, 27)
box("c", 3, 13, 25, 26)
line("f", 4, 13, 25, 13, 27, 14)
line("b", 27, 15, 27, 25)
box("1", 5, 15, 16, 25)
box("J", 6, 16, 15, 24)
oval("I", 6, 16, 15, 24)
for x in range(6, 16, 2):
    line("K", x, 16, x, 24)
    dots("M", x, 16, x, 17)
for y in (18, 21, 24):
    line("1", 6, y, 15, y)
box("I", 18, 15, 24, 19)
box("f", 19, 16, 23, 18)
line("B", 21, 16, 21, 18)
dots("7", 19, 16, 23, 16)
for x in (19, 23):
    box("I", x - 1, 21, x + 1, 24)
    box("5", x - 1, 21, x, 22)
    dots("7", x - 1, 21)
line("f", 3, 14, 3, 22)
line("e", 4, 26, 19, 26)
done(9)

# 10. Sage tool case for the mobile lab with brass locks and a flask stencil.
begin()
box("h", 10, 5, 21, 11)
box("j", 11, 4, 20, 6)
line("l", 11, 4, 20, 4)
box("@", 12, 6, 19, 7)
box("h", 3, 10, 28, 26)
poly("j", 3, 10, 6, 8, 25, 8, 28, 10, 28, 24, 25, 27, 5, 27, 3, 25)
poly("k", 3, 10, 6, 8, 25, 8, 27, 10, 24, 12, 4, 12)
line("m", 4, 10, 6, 8, 24, 8)
line("h", 25, 13, 28, 10, 28, 24, 25, 27)
line("h", 3, 15, 25, 15, 28, 12)
line("l", 3, 16, 25, 16)
line("k", 4, 11, 4, 25, 23, 25)
line("l", 3, 11, 23, 11)
line("i", 5, 27, 25, 27, 25, 13)
for x in (6, 20):
    box("h", x - 1, 13, x + 3, 18)
    box("d", x, 13, x + 2, 17)
    line("g", x, 13, x + 2, 13)
    line("f", x, 15, x + 2, 15)
    dots("a", x + 1, 16)
stamp(10, 13, """
 .hhhhhhh.
 .h77777h.
 .hh7h7hh.
 ..h7h7h..
 .h7hhh7h.
 .h7ttt7h.
 h7tttut7h
 h7tuttv7h
 h7777777h
 .hhhhhhh.
""")
for x in (3, 22):
    line("K", x, 24, x, 26, x + 3, 26)
    dots("5", x, 24, x + 1, 26)
done(10)

# 11. White first-aid tin with a red clasp and embossed cross.
begin()
box("B", 10, 5, 21, 10)
box("D", 11, 4, 20, 6)
line("F", 12, 4, 19, 4)
box("@", 12, 6, 19, 7)
poly("K", 4, 10, 7, 8, 25, 8, 28, 11, 28, 24, 25, 27, 5, 27, 3, 25, 3, 12)
poly("6", 3, 11, 6, 8, 24, 8, 25, 10, 25, 24, 23, 26, 5, 26, 3, 24)
box("7", 5, 10, 23, 22)
line("5", 5, 24, 24, 24, 24, 11, 27, 10)
line("v", 4, 10, 6, 8, 23, 8)
box("B", 3, 14, 27, 16)
line("D", 3, 14, 23, 14)
line("A", 24, 15, 27, 13)
box("6", 7, 10, 21, 23)
box("7", 7, 10, 20, 22)
box("B", 12, 11, 16, 21)
box("B", 9, 14, 19, 18)
box("D", 12, 11, 15, 20)
box("D", 9, 14, 18, 17)
line("E", 9, 14, 12, 14, 12, 11, 15, 11)
for x in (4, 22):
    box("I", x, 13, x + 1, 17)
    box("4", x, 13, x + 1, 15)
    dots("7", x, 13)
line("6", 26, 11, 26, 12)
dots("M", 4, 22, 5, 23, 6, 24, 21, 25)
done(11)

if __name__ == "__main__":
    sheet.save(root / "Items.png")
    preview = Image.new("RGBA", (6 * 34, 2 * 34), "#253330")
    for i in range(12):
        tile = sheet.crop((32 * i, 0, 32 * i + 32, 32))
        preview.alpha_composite(tile, (34 * (i % 6) + 1, 34 * (i // 6) + 1))
    preview.resize((1224, 408), Image.Resampling.NEAREST).save(root / "ItemsPreview.png")
