"""Arka plan: dağlar, Ankara Kalesi, Anıtkabir, Kocatepe, Atakule, apartmanlar ve ağaçlar."""
import math
import random

CSS = ("@keyframes sway{0%,100%{transform:skewX(-1.6deg)}50%{transform:skewX(1.6deg)}}"
       "@keyframes wave{0%,100%{transform:skewY(-5deg) scaleX(1)}50%{transform:skewY(6deg) scaleX(.92)}}")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {extra}/>'


def path(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def ridge(rnd, base, amp, step, fill, ground=302):
    """Kırıklı, doğal görünümlü tepe çizgisi."""
    pts, y = [], base
    for x in range(0, 901 + step, step):
        y = max(base - amp, min(base + amp, y + rnd.uniform(-amp, amp) * .55))
        pts.append((x, y))
    d = "M" + " ".join(f"{x} {y:.0f}" for x, y in pts) + f" L900 {ground} L0 {ground}Z"
    return path(d, fill), pts


def flag(x, y, scale=1.0, speed=1.6):
    return (f'<g transform="translate({x} {y}) scale({scale})"><g style="animation:wave {speed}s ease-in-out infinite">'
            '<rect width="21" height="14" fill="#e30a17"/><circle cx="8" cy="7" r="4" fill="#fff"/><circle cx="9.2" cy="7" r="3.2" fill="#e30a17"/>'
            '<path d="M14 4.6l.7 1.7 1.8.1-1.4 1.2.5 1.8-1.6-1-1.6 1 .5-1.8-1.4-1.2 1.8-.1Z" fill="#fff"/></g></g>')


def pine(x, y, h, fill, snow, delay):
    d = (f"M0 {-h}L{h * .2:.1f} {-h * .66:.1f}H{h * .11:.1f}L{h * .28:.1f} {-h * .36:.1f}H{h * .16:.1f}L{h * .36:.1f} {-h * .08:.1f}"
         f"H{-h * .36:.1f}L{-h * .16:.1f} {-h * .36:.1f}H{-h * .28:.1f}L{-h * .11:.1f} {-h * .66:.1f}H{-h * .2:.1f}Z")
    cap = path(f"M0 {-h}L{h * .15:.1f} {-h * .73:.1f}L0 {-h * .78:.1f}L{-h * .15:.1f} {-h * .73:.1f}Z", "#eef5ff") if snow else ""
    return (f'<g transform="translate({x:.0f} {y})"><g style="animation:sway 4s ease-in-out {delay:.1f}s infinite">'
            f'{rect(-1.2, -h * .1, 2.4, h * .1, fill)}{path(d, fill)}{cap}</g></g>')


def tree(rnd, x, y, h, month, snow, dark, mix, delay):
    """Mevsime göre: kışın çıplak, sonbaharda sarı-turuncu, diğer aylarda yeşil."""
    trunk = mix("#5b4334", "#0d0d18", dark * .8)
    branches = f"M0 0V{-h * .55:.1f}"
    for side, at, ln in ((-1, .3, .34), (1, .42, .36), (-1, .52, .3), (1, .58, .26), (-1, .55, .42), (1, .55, .46)):
        bx, by = side * h * ln * .7, -h * (at + ln)
        branches += f"M0 {-h * at:.1f}Q{bx * .3:.1f} {-h * (at + ln * .6):.1f} {bx:.1f} {by:.1f}M{bx * .55:.1f} {by * .82:.1f}l{side * h * .12:.1f} {-h * .03:.1f}"
    out = f'<path d="{branches}" fill="none" stroke="{trunk}" stroke-width="1.6" stroke-linecap="round"/>'
    if month not in (12, 1, 2):
        leaf = mix("#c9772a" if month in (10, 11) else "#4f8a52", "#0f1b22", dark * .75)
        out += "".join(f'<circle cx="{rnd.uniform(-h * .28, h * .28):.1f}" cy="{-h * rnd.uniform(.55, .95):.1f}" r="{h * rnd.uniform(.11, .19):.1f}" '
                       f'fill="{leaf}" opacity=".88"/>' for _ in range(14))
    if snow:
        out += f'<path d="{branches}" transform="translate(0 -1.2)" fill="none" stroke="#eef5ff" stroke-width=".8" opacity=".8"/>'
    return f'<g transform="translate({x:.0f} {y})"><g style="animation:sway 5s ease-in-out {delay:.1f}s infinite">{out}</g></g>'


def gazi(add, mix, tone, lit, night, snow, dark):
    """Gazi Üniversitesi Rektörlük binası (Mimar Kemaleddin): simetrik taş cephe, sivri kemerler, geniş saçaklar."""
    stone = mix(tone("#e3cfa6", .06), "#8d7a5e", .45 if night else 0)
    trim = mix(stone, "#ffffff", .22 if not night else .08)
    deep = mix(stone, "#2a2030", .35)
    roof = "#eef5ff" if snow else mix(tone("#a84e3a", .06), "#6b3b36", .35 if night else 0)
    glass = "#ffd98a" if lit else mix("#38506a", "#0a0f22", dark)
    arch = lambda x, y, w, h: path(f"M{x} {y + h}V{y + w * .7:.1f}Q{x} {y + w * .15:.1f} {x + w / 2} {y}Q{x + w} {y + w * .15:.1f} {x + w} {y + w * .7:.1f}V{y + h}Z",
                                   glass, f'stroke="{trim}" stroke-width=".9"')
    eave = lambda x, y, w, h: path(f"M{x - 5} {y}L{x + 6} {y - h}H{x + w - 6}L{x + w + 5} {y}Z", roof) + rect(x - 5, y, w + 10, 2, deep)
    if lit:
        add('<ellipse cx="216" cy="292" rx="96" ry="20" fill="url(#lamp)" opacity=".18"/>')
    # kanatlar
    for x in (148, 236):
        add(rect(x, 265, 48, 37, stone) + eave(x, 265, 48, 8))
        for k in range(4):
            add(arch(x + 6 + k * 10.4, 270, 6, 11) + rect(x + 6 + k * 10.4, 286, 6, 9, glass, f'stroke="{trim}" stroke-width=".8"'))
    # köşk biçimli uç bölümler
    for x in (132, 278):
        add(rect(x, 258, 22, 44, stone) + eave(x, 258, 22, 10) + arch(x + 6, 263, 10, 17) + arch(x + 7, 285, 8, 11))
    # orta bölüm ve anıtsal giriş
    add(rect(192, 254, 48, 48, stone) + eave(192, 254, 48, 12))
    add("".join(arch(198 + k * 13, 258, 10, 14) for k in range(3)))
    add(rect(194, 274.5, 44, 8, "#f6e6bd" if lit else trim) +
        '<text x="216" y="280.4" text-anchor="middle" font-size="5.2" font-weight="700" fill="#3a2a1c">GAZİ ÜNİVERSİTESİ</text>')
    add(arch(207, 284, 18, 18) + arch(196, 287, 8, 13) + arch(228, 287, 8, 13))
    add(rect(128, 283, 176, 1.2, deep, 'opacity=".6"') + rect(130, 298, 172, 4, deep))
    add('<path d="M216 242v-20" stroke="#d5d8e0" stroke-width="1.1"/>' + flag(216.5, 222, .6, 1.5))


def draw(add, mix, low, dark, night, snow, wet, temp, month):
    """Sahneyi ekler; çatılardaki baca ağızlarının konumlarını döndürür."""
    rnd = random.Random(17)
    lit = dark > .25
    # gece pus yok: uzak katmanlar koyu, yapılar gökyüzünden net ayrılır
    tone = lambda day, haze: mix(mix(day, low, haze * (1 - dark)), "#0d142e" if haze >= .22 else "#1b2647", dark * (.84 if haze >= .22 else .6))

    # 1) uzak dağlar, kışın karlı zirveler
    far, pts = ridge(rnd, 226, 30, 45, tone("#6f8cab", .45))
    add(far)
    if temp < 6 or snow:
        for (x0, y0), (x1, y1), (x2, y2) in zip(pts, pts[1:], pts[2:]):
            if y1 < y0 and y1 < y2 and y1 < 232:
                add(path(f"M{x1} {y1:.0f}L{x1 + 19} {y1 + (y2 - y1) * .42 + 3:.0f}l-8 -2-5 6-6-5-7 5-5-4-9 3L{x1 - 19} {y1 + (y0 - y1) * .42 + 3:.0f}Z",
                         mix("#f4f8ff", "#3f4a70", dark), f'opacity="{.55 - dark * .25:.2f}"'))
    # 2) yakın sırtlar ve üzerindeki evlerin ışıkları
    hill, _ = ridge(rnd, 254, 12, 30, tone("#667f8f", .28))
    add(hill)
    for _ in range(150):
        x, y = rnd.uniform(0, 900), rnd.uniform(258, 290)
        add(rect(x, y, rnd.uniform(3, 7), rnd.uniform(2.5, 4.5), tone(rnd.choice(["#c9b6a4", "#b9867a", "#d8d2c6"]), .4)))
        if lit and rnd.random() < .45:
            add(rect(x + 1, y + 1, 1.6, 1.6, "#ffd98a"))

    # 3) Ankara Kalesi
    stone = mix(tone("#8f7a6a", .1), "#a8845c", .6 if night else 0)     # gece aydınlatılır
    add(path("M70 302C100 262 130 238 172 236H236C270 242 292 268 322 302Z", tone("#6d7c6a", .22)))
    wall = "M128 248v-17h5v4h5v-4h5v4h5v-4h5v17h9v-24h5v4h5v-4h5v4h5v-4h5v24h11v-18h5v4h5v-4h5v4h5v-4h5v18h9v-13h5v4h5v-4h5v13l8 9H118Z"
    add(path(wall, stone))
    add(path("M137 248v-9a3 3 0 0 1 6 0v9zM180 248v-12a4 4 0 0 1 8 0v12zM224 248v-9a3 3 0 0 1 6 0v9z", "#ffcf7a" if lit else "#3c3440", 'opacity=".75"'))
    add('<path d="M184 224v-22" stroke="#2c2f3a" stroke-width="1.3"/>' + flag(184.5, 202, .62, 1.4))

    # 4) Anıttepe ve Anıtkabir
    marble = mix(mix("#d9c9a3", low, .18), "#8a7a62" if night else "#3a3a4c", dark * .8)
    shade = mix(marble, "#2a2436", .45)
    add(path("M300 302C322 270 348 258 372 257H452C482 260 506 278 524 302Z", tone("#5f7462", .2)))
    if lit:
        add('<ellipse cx="412" cy="240" rx="74" ry="30" fill="url(#lamp)" opacity=".18"/>')
    for i, (x, w) in enumerate(((356, 112), (361, 102), (366, 92))):
        add(rect(x, 254 - i * 3.5, w, 3.5, marble if i % 2 == 0 else shade))
    add(rect(370, 223, 84, 24, shade))
    for i in range(12):
        x = 371 + i * 7.2
        add(rect(x, 223, 3.4, 24, marble) + rect(x - .6, 222, 4.6, 1.6, marble) + rect(x - .6, 245.6, 4.6, 1.6, marble))
    add(rect(367, 215, 90, 7, marble) + rect(367, 219.4, 90, 1, shade) + rect(377, 207, 70, 8, marble))
    add("".join(rect(380 + i * 6.6, 209, 3, 3.6, shade) for i in range(10)))
    add('<path d="M330 262v-52" stroke="#d5d8e0" stroke-width="1.6"/>' + flag(330.8, 210, 1.05, 1.8))
    for i in range(16):
        x = 308 + i * 13.6 + rnd.uniform(-3, 3)
        if not 362 < x < 462:
            add(pine(x, rnd.randint(280, 296), rnd.uniform(15, 25), tone("#33553f", .1), snow, -rnd.random() * 4))

    # 5) Kocatepe Camii
    body, dome = tone("#c3c6c9", .24), tone("#8ea0b0", .2)
    minaret = lambda x, top: (path(f"M{x - 2.4} 300L{x - 1.6} {top + 16}h3.2L{x + 2.4} 300Z", body) +
                              path(f"M{x - 2.2} {top + 16}L{x} {top}l2.2 16Z", dome) +
                              "".join(rect(x - 4.5, y, 9, 2.6, body) + (rect(x - 3.5, y - 2, 7, 1.4, "#ffd98a") if lit else "")
                                      for y in (top + 27, top + 48)) +
                              f'<path d="M{x} {top}v-5" stroke="{dome}" stroke-width="1"/>')
    if lit:
        add('<ellipse cx="583" cy="270" rx="56" ry="32" fill="url(#lamp)" opacity=".16"/>')
        body, dome = mix(body, "#8d8577", .45), mix(dome, "#6f7f96", .45)
    add(minaret(538, 196) + minaret(628, 196))
    add(rect(549, 257, 68, 45, body) + path("M560 257C560 222 606 222 606 257Z", dome) + rect(558, 254, 50, 4, body))
    add("".join(path(f"M{x - 11} 268C{x - 11} 250 {x + 11} 250 {x + 11} 268Z", dome) for x in (556, 610)))
    add('<path d="M583 231v-10" stroke="#e8c45a" stroke-width="1.4"/><path d="M586 217a3.6 3.6 0 1 0 0 6 4.6 4.6 0 0 1 0-6Z" fill="#e8c45a"/>')
    add("".join(path(f"M{x} 283v-9a3.5 3.5 0 0 1 7 0v9Z", "#ffd98a" if lit else mix(body, "#1d2233", .5)) for x in range(554, 610, 11)))
    add(minaret(525, 176) + minaret(641, 176))

    # 6) Atakule
    shaft = tone("#d3d7dc", .2)
    add(path("M670 302C674 252 675 214 675 182h9c0 32 1 70 5 120Z", shaft) + path("M680 182c1 32 3 76 9 120h-5c-3-42-4-84-4-120Z", "#000", 'opacity=".18"'))
    add(path("M661 176L675 190h9L698 176Z", shaft))
    add('<ellipse cx="679.5" cy="170" rx="27" ry="11" fill="' + tone("#4d86a8", .15) + '"/>')
    add("".join(rect(657 + i * 6.4, 166 + abs(i - 3.5) * .5, 4.4, 7 - abs(i - 3.5) * .7, "#ffe6a3" if lit else "#bfe3f5", 'opacity=".85"') for i in range(8)))
    add(f'<ellipse cx="679.5" cy="163" rx="24" ry="5" fill="{shaft}"/>')
    add(path("M664 162C665 141 694 141 695 162Z", tone("#e1e5ea", .15)) + path("M672 162c0-13 4-18 7.5-18s7.5 5 7.5 18", "none", f'stroke="{tone("#9aa4b0", .2)}" stroke-width="1"'))
    add(f'<path d="M679.5 146v-25" stroke="{shaft}" stroke-width="2"/>')
    add('<circle cx="679.5" cy="120" r="2.2" fill="#ff4d4d" style="animation:blinker 1.8s infinite"/>')

    # 7) ön plandaki apartmanlar ve ağaçlar
    city = random.Random(5)
    near = tone("#566a80", .12)
    lights = .42 if night else (.2 if dark > .2 or wet or snow else 0)
    x, i = -6, 0
    chimneys = []
    while x < 900:
        bw = city.randint(36, 60)
        open_view = 100 < x + bw / 2 < 700                    # anıtların ve Gazi binasının önü açık kalsın
        bh = city.randint(12, 22) if open_view else city.randint(30, 56)
        y = 300 - bh
        face = tone(city.choice(["#c98f6f", "#d9c4a0", "#9fb0bd", "#b7796a", "#cfd0c8", "#8fa58f"]), .1)
        add(rect(x, y, bw, bh + 2, face) + rect(x + bw * .76, y, bw * .24, bh + 2, "#000", 'opacity=".16"'))
        roof = "#eef5ff" if snow else tone("#9c4a3c", .1)
        if not open_view and i % 3 == 1:
            add(rect(x + bw * .66, y - 16, 7, 14, tone("#8a5446", .1)) + rect(x + bw * .66 - 1, y - 18, 9, 3, roof))
            chimneys.append((x + bw * .66 + 3.5, y - 22))
        if city.random() < .6:
            add(path(f"M{x - 3} {y}L{x + 7} {y - 9}H{x + bw - 7}L{x + bw + 3} {y}Z", roof))
            add("".join(rect(x + 8 + k * 7, y - 8, 1, 7, "#000", 'opacity=".12"') for k in range(int((bw - 14) / 7))))
        else:
            add(rect(x - 2, y - 3, bw + 4, 4, roof))
            add(f'<path d="M{x + 10} {y - 3}v-11m-4 2h8m-7 4h6" stroke="{near}" stroke-width="1" fill="none"/>')
            add(f'<circle cx="{x + bw - 11}" cy="{y - 7}" r="4" fill="{tone("#d6dbe2", .1)}"/>')
        for wy in range(y + 6, 290, 13):
            for wx in range(x + 6, x + bw - 9, 12):
                v = city.random()
                glass = ("#ffd98a" if v > .06 else "#bfe0ff") if v < lights else mix("#33485f", "#0a0f22", dark)
                flick = f'style="animation:glow {3 + v * 9:.1f}s ease-in-out infinite"' if v < min(lights, .1) else ""
                add(rect(wx, wy, 6, 7.5, glass, flick) + rect(wx + 2.7, wy, .6, 7.5, face) + rect(wx - 1, wy + 7.5, 8, 1.4, "#fff", 'opacity=".28"'))
            if city.random() < .3:
                add(rect(x + 3, wy + 9, bw * .5, 2, "#000", 'opacity=".25"'))
        gap = city.randint(2, 6)
        x += bw + gap
        i += 1
        if i % 2 == 0:
            add(tree(city, x - gap / 2, 301, city.uniform(24, 36), month, snow, dark, mix, -city.random() * 5))
    gazi(add, mix, tone, lit, night, snow, dark)
    for px, ph in ((118, 30), (310, 26), (322, 19)):
        add(pine(px, 301, ph, tone("#2f5a40", .06), snow, -px % 4))
    return [c for c in chimneys if not 124 < c[0] < 308]
