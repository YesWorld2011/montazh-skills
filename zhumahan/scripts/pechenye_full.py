"""Карточка на весь экран 9:16: печенье с яблоком."""
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1080, 1920
GREEN, YELLOW, DARK = (11, 82, 44), (255, 214, 10), (30, 8, 18)

def font(weight, size):
    return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{weight}.otf', size)

src = ImageOps.exif_transpose(Image.open('input/zhumahan-2/pechenye-alma.jpg')).convert('RGB')
src = src.resize((round(src.width * H / src.height), H), Image.LANCZOS)
left = min(round(src.width * 100 / 1500), src.width - W)
im = src.crop((left, 0, left + W, H)).convert('RGBA')

layer = Image.new('RGBA', (W, H))
d = ImageDraw.Draw(layer)
d.rounded_rectangle((30, 40, W - 30, 320), 36, fill=GREEN + (240,))
d.rounded_rectangle((30, 1530, W - 30, 1880), 36, fill=GREEN + (240,))

def text(y, s, weight, size, color):
    while d.textlength(s, font=font(weight, size)) > W - 120:
        size -= 2
    d.text((W / 2, y), s, font=font(weight, size), fill=color, anchor='mm')

text(100, '«ЖҰМАХАН» СУПЕРМАРКЕТІ', 'Black', 56, 'white')
text(195, 'Пештен жаңа шықты!', 'Black', 76, YELLOW)
text(275, 'Только из печи!', 'Medium', 42, 'white')
text(1600, 'Алма қосылған құм печеньесі', 'Black', 58, 'white')
text(1668, 'Песочное печенье с яблоком', 'Medium', 40, 'white')
d.rounded_rectangle((330, 1720, 750, 1852), 66, fill=YELLOW)
text(1786, '120 ₸', 'Black', 92, DARK)

Image.alpha_composite(im, layer).convert('RGB').save('output/zhumahan/pechenye-alma-full.jpg', quality=92)
