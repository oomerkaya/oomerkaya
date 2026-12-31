"""Tüy dokulu tekir kedi: oturan (yalanan), kıvrılıp uyuyan ve yürüyen halleri."""
import math
import random
import re

COAT, DARK, LIGHT, STRIPE, CREAM, LINE = "#d98a3f", "#a55a22", "#f2b56b", "#8a4517", "#f8ead4", "#4a2710"

CSS = (
    "@keyframes breathe{0%,100%{transform:scale(1,1)}45%{transform:scale(1.018,1.028)}}"
    "@keyframes sway0{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(7deg)}}"
    "@keyframes sway1{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(12deg)}}"
    "@keyframes sway2{0%,100%{transform:rotate(-14deg)}50%{transform:rotate(18deg)}}"
    "@keyframes blink{0%,45%,49%,91%,95%,100%{transform:scaleY(1)}47%,93%{transform:scaleY(.06)}}"
    "@keyframes ear{0%,70%,80%,100%{transform:rotate(0)}73%{transform:rotate(-12deg)}76%{transform:rotate(4deg)}}"
    "@keyframes look{0%,22%,100%{transform:translate(0,0)}27%,44%{transform:translate(-2px,0)}52%,70%{transform:translate(2px,-.5px)}78%,90%{transform:translate(0,1px)}}"
    "@keyframes whisk{0%,86%,100%{transform:rotate(0)}89%{transform:rotate(2.5deg)}93%{transform:rotate(-1.5deg)}}"
    # 16 saniyede bir pati yalayıp yüzünü temizler
    "@keyframes paw{0%,58%,88%,100%{opacity:0}60%,86%{opacity:1}}"
    "@keyframes leg{0%,58%,88%,100%{opacity:1}60%,86%{opacity:0}}"
    "@keyframes lick{0%,58%,90%,100%{transform:rotate(0) translate(0,0)}62%,66%,70%,74%{transform:rotate(9deg) translate(2px,5px)}64%,68%,72%{transform:rotate(11deg) translate(2px,8px)}78%,84%{transform:rotate(-8deg) translate(0,2px)}81%{transform:rotate(6deg) translate(2px,4px)}}"
    "@keyframes rub{0%,62%,66%,70%,74%{transform:translate(0,0)}64%,68%,72%{transform:translate(0,3px)}79%,85%{transform:translate(4px,-13px)}82%{transform:translate(1px,-3px)}}"
    "@keyframes zzz{0%{opacity:0;transform:translate(0,0)}25%{opacity:.9}100%{opacity:0;transform:translate(22px,-40px)}}"
)


def bezier_points(d, step=3.2):
    """Yalnızca mutlak M, C ve Z içeren bir yol üzerinde nokta ve teğet üretir."""
    nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", d)]
    p0 = (nums[0], nums[1])
    for i in range(2, len(nums) - 5, 6):
        p1, p2, p3 = [(nums[i + j], nums[i + j + 1]) for j in (0, 2, 4)]
        n = max(2, int(math.dist(p0, p3) / step))
        for k in range(n):
            t = k / n
            u = 1 - t
            yield tuple(u**3 * p0[c] + 3 * u * u * t * p1[c] + 3 * u * t * t * p2[c] + t**3 * p3[c] for c in (0, 1))
        p0 = p3


def furry(ident, d, fill, rnd, centre, strokes=160, fuzz=True, stripes=""):
    """Bir vücut parçası: dolgu + kenarda tüy püskülleri + içte yön alan tüy çizgileri."""
    cx, cy = centre
    pts = list(bezier_points(d))
    out = []
    if fuzz:
        tufts = []
        for x, y in pts:
            a = math.atan2(y - cy, x - cx) + rnd.uniform(-.25, .25) + .35
            ln = rnd.uniform(1.6, 3.8)
            tufts.append(f"M{x:.1f} {y:.1f}l{math.cos(a) * ln:.1f} {math.sin(a) * ln:.1f}")
        out.append(f'<path d="{"".join(tufts)}" stroke="{DARK}" stroke-width="1.1" stroke-linecap="round" fill="none" opacity=".85"/>')
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    out.append(f'<clipPath id="{ident}"><path d="{d}"/></clipPath><path d="{d}" fill="{fill}"/><g clip-path="url(#{ident})">{stripes}')
    hairs = {LIGHT: [], DARK: []}
    for _ in range(strokes):
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        a = math.atan2(y - cy, x - cx) * .45 + math.pi / 2 * .55 + rnd.uniform(-.2, .2)
        ln = rnd.uniform(3, 7)
        hairs[LIGHT if rnd.random() < .55 else DARK].append(f"M{x:.1f} {y:.1f}l{math.cos(a) * ln:.1f} {math.sin(a) * ln:.1f}")
    for col, segs in hairs.items():
        out.append(f'<path d="{"".join(segs)}" stroke="{col}" stroke-width=".7" stroke-linecap="round" fill="none" opacity=".55"/>')
    # alt kenarda hacim veren gölge
    out.append(f'<path d="{d}" fill="none" stroke="#3d1f0a" stroke-width="7" opacity=".16"/></g>')
    return "".join(out)


def defs():
    def grad(i, stops, kind="radialGradient", extra='cx=".42" cy=".32" r=".78"'):
        body = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
        return f'<{kind} id="{i}" {extra}>{body}</{kind}>'
    return (grad("coat", [(0, "#f0a855"), (.6, COAT), (1, "#9c541f")])
            + grad("bib", [(0, "#fffaf0"), (1, "#e6cfaa")])
            + grad("iris", [(0, "#e8e06a"), (.6, "#a9b83a"), (1, "#5d6a1c")], extra='cx=".5" cy=".55" r=".6"'))


def tail(rnd):
    """Üç eklemli kuyruk: her eklem gecikmeli sallanır, dalga hareketi oluşur."""
    segs = [((0, 0), (16, 10), (34, 2), 14.5), ((0, 0), (12, -9), (10, -28), 13), ((0, 0), (-2, -17), (9, -30), 11.5)]

    def build(i):
        _, c, e, w = segs[i]
        d = f"M0 0Q{c[0]} {c[1]} {e[0]} {e[1]}"
        fuzz = []
        for k in range(26):
            t = k / 25
            x = 2 * (1 - t) * t * c[0] + t * t * e[0]
            y = 2 * (1 - t) * t * c[1] + t * t * e[1]
            for side in (-1, 1):
                a = math.atan2(e[1], e[0]) + side * rnd.uniform(1, 1.5)
                r = w / 2 - 1
                fuzz.append(f"M{x + math.cos(a) * r:.1f} {y + math.sin(a) * r:.1f}l{math.cos(a - side * .6) * 3:.1f} {math.sin(a - side * .6) * 3:.1f}")
        tip = i == 2
        inner = (f'<path d="{d}" fill="none" stroke="{COAT}" stroke-width="{w}" stroke-linecap="round"/>'
                 f'<path d="{d}" fill="none" stroke="{STRIPE}" stroke-width="{w - 1}" stroke-dasharray="4 9" stroke-dashoffset="-6" opacity=".75"/>'
                 f'<path d="{"".join(fuzz)}" stroke="{DARK}" stroke-width="1" stroke-linecap="round" opacity=".8"/>')
        if tip:
            inner += f'<path d="M5 -23Q7 -27 9 -30" fill="none" stroke="{CREAM}" stroke-width="{w - .5}" stroke-linecap="round"/>'
        child = "" if tip else f'<g transform="translate({e[0]} {e[1]})">{build(i + 1)}</g>'
        return f'<g style="animation:sway{i} 3.6s ease-in-out {-3.6 + i * .45:.2f}s infinite">{inner}{child}</g>'

    return f'<g transform="translate(28 -13)">{build(0)}</g>'


def eye(x, mirror, dark):
    pupil = 2 + 3.2 * dark                       # karanlıkta göz bebeği büyür
    shape = "M-8.5 1C-6 -6 3 -7.5 8.5 -2.5C5 5.5 -4 6.5 -8.5 1Z"
    return (f'<g transform="translate({x} -3) scale({mirror} 1)"><g style="animation:blink 6.5s ease-in-out infinite">'
            f'<clipPath id="eye{mirror}"><path d="{shape}"/></clipPath><path d="{shape}" fill="url(#iris)"/>'
            f'<g clip-path="url(#eye{mirror})"><g style="animation:look 11s ease-in-out infinite">'
            f'<ellipse rx="{pupil:.1f}" ry="6.2" fill="#120c06"/></g><path d="M-9 -8H9V-3.5Q0 -7 -9 -1Z" fill="#000" opacity=".28"/>'
            '<circle cx="-2.6" cy="-2.6" r="1.5" fill="#fff"/><circle cx="2.4" cy="2.2" r=".8" fill="#fff" opacity=".7"/></g>'
            f'<path d="{shape}" fill="none" stroke="{LINE}" stroke-width="1.3"/></g></g>')


def head(rnd, closed, dark=0, groom=False):
    out = []
    for side, delay in ((-1, 0), (1, -3.1)):
        out.append(f'<g transform="scale({side} 1)"><g style="animation:ear 9s ease-in-out {delay}s infinite;transform-origin:19px -15px">'
                   + furry(f"ear{side}{int(closed)}", "M8 -23C14 -33 22 -40 29 -42C32 -32 32 -18 27 -7C20 -12 14 -18 8 -23Z", COAT, rnd, (19, -18), 25)
                   + '<path d="M14 -23C18 -29 23 -34 27 -36C28 -28 28 -20 25 -13C21 -17 17 -20 14 -23Z" fill="#dd9388"/>'
                   + f'<path d="M17 -20l7 -10M20 -17l6 -9M23 -15l4 -7" stroke="{CREAM}" stroke-width=".8" opacity=".9"/></g></g>')
    face = "M0 -28C17 -28 30 -16 31 -1C35 7 31 11 28 13C23 22 12 27 0 27C-12 27 -23 22 -28 13C-31 11 -35 7 -31 -1C-30 -16 -17 -28 0 -28Z"
    marks = (f'<g fill="none" stroke="{STRIPE}" stroke-linecap="round" opacity=".85">'
             '<path d="M-11 -27Q-8 -20 -7 -13M0 -29V-13M11 -27Q8 -20 7 -13" stroke-width="3"/>'
             '<path d="M-32 -2Q-24 -1 -19 4M-32 7Q-25 7 -21 11M32 -2Q24 -1 19 4M32 7Q25 7 21 11" stroke-width="2.6"/></g>')
    out.append(furry(f"face{int(closed)}", face, "url(#coat)", rnd, (0, 0), 210, stripes=marks))
    # burun sırtı, ağız çevresi ve çene
    out.append(f'<path d="M-5 -10Q0 -13 5 -10L4 6H-4Z" fill="{LIGHT}" opacity=".55"/>'
               '<ellipse cy="19" rx="10" ry="6.5" fill="url(#bib)"/>'
               '<ellipse cx="-7" cy="13" rx="9.5" ry="7.5" fill="url(#bib)"/><ellipse cx="7" cy="13" rx="9.5" ry="7.5" fill="url(#bib)"/>'
               '<path d="M-4.6 6.5Q0 4.5 4.6 6.5Q3 10.5 0 11.5Q-3 10.5 -4.6 6.5Z" fill="#c4655f"/>'
               '<path d="M-2.6 7Q0 6 2.6 7" stroke="#f0aaa0" stroke-width="1" fill="none"/>'
               f'<path d="M0 11.5V15Q-3 19 -7.5 16.5M0 15Q3 19 7.5 16.5" fill="none" stroke="{LINE}" stroke-width="1.1" stroke-linecap="round"/>'
               f'<g fill="{STRIPE}" opacity=".7"><circle cx="-9" cy="11" r=".8"/><circle cx="-12" cy="14" r=".8"/><circle cx="-8" cy="15" r=".8"/>'
               '<circle cx="9" cy="11" r=".8"/><circle cx="12" cy="14" r=".8"/><circle cx="8" cy="15" r=".8"/></g>')
    if groom:
        out.append('<ellipse cy="18" rx="2.6" ry="3.4" fill="#e8847e" style="animation:paw 16s linear infinite;opacity:0"/>')
    if closed:
        out.append(f'<path d="M-21 -3Q-14 3 -6 -1M6 -1Q14 3 21 -3" fill="none" stroke="{LINE}" stroke-width="1.8" stroke-linecap="round"/>')
    else:
        out.append(eye(-13.5, 1, dark) + eye(13.5, -1, dark))
    for side in (-1, 1):
        out.append(f'<g transform="scale({side} 1)"><g style="animation:whisk 7s ease-in-out infinite;transform-origin:9px 13px" fill="none" stroke="#fffaf0" stroke-width=".7" stroke-linecap="round">'
                   '<path d="M9 11Q28 5 49 6M10 13.5Q30 12 50 17M9 16Q26 19 43 28"/><path d="M11 -12Q18 -21 27 -23M15 -10Q23 -16 31 -16" opacity=".8"/></g></g>')
    return "".join(out)


def sitting(rnd, dark, groom, scarf):
    out = [tail(rnd), '<g style="animation:breathe 3.4s ease-in-out infinite">']
    for side in (-1, 1):
        out.append(f'<g transform="scale({side} 1)">'
                   + furry(f"haunch{side}", "M10 0C6 -20 12 -44 26 -44C40 -42 45 -18 38 -4C32 2 18 2 10 0Z", "url(#coat)", rnd, (25, -20), 90,
                           stripes=f'<path d="M22 -38Q32 -32 45 -34M24 -28Q34 -21 46 -23M26 -16Q34 -10 45 -11" fill="none" stroke="{STRIPE}" stroke-width="3.4" stroke-linecap="round" opacity=".75"/>')
                   + '<ellipse cx="30" cy="-4" rx="12" ry="5.5" fill="url(#bib)"/></g>')
    torso = "M-19 -4C-31 -28 -27 -58 -18 -76C-8 -84 8 -84 18 -76C27 -58 31 -28 19 -4C8 1 -8 1 -19 -4Z"
    out.append(furry("torso", torso, "url(#coat)", rnd, (0, -55), 190,
                     stripes=f'<path d="M-30 -54Q-20 -50 -14 -53M-31 -40Q-22 -35 -16 -39M30 -54Q20 -50 14 -53M31 -40Q22 -35 16 -39" fill="none" stroke="{STRIPE}" stroke-width="3" stroke-linecap="round" opacity=".7"/>'))
    bib = "M0 -74C-12 -68 -17 -52 -12 -36C-8 -24 -4 -20 0 -18C4 -20 8 -24 12 -36C17 -52 12 -68 0 -74Z"
    out.append(furry("bibc", bib, "url(#bib)", rnd, (0, -55), 40, fuzz=False))
    out.append(f'<path d="{"".join(f"M{x:.1f} {y:.1f}l{rnd.uniform(-1.5, 1.5):.1f} {rnd.uniform(3, 6):.1f}" for x, y in bezier_points(bib, 2.6))}" stroke="#fdf3e0" stroke-width="1" stroke-linecap="round"/></g>')

    def foreleg(side):
        d = "M3 -44C2 -30 3 -16 4 -6C8 -3 16 -3 18 -6C18 -18 19 -32 18 -44C13 -49 7 -49 3 -44Z"
        toes = f'<path d="M8 -3.5v3.5M13 -3.5v3.5" stroke="#b89672" stroke-width="1"/>'
        return (f'<g transform="scale({side} 1)">' + furry(f"leg{side}", d, "url(#coat)", rnd, (10, -30), 35,
                stripes=f'<path d="M0 -26Q10 -22 22 -27M0 -16Q10 -12 22 -17" fill="none" stroke="{STRIPE}" stroke-width="2.6" opacity=".7"/>')
                + '<ellipse cx="11" cy="-4" rx="10.5" ry="6" fill="url(#bib)"/>' + toes + "</g>")

    out.append(foreleg(-1))
    out.append(f'<g style="animation:leg 16s linear infinite">{foreleg(1)}</g>' if groom else foreleg(1))
    if scarf:
        out.append('<path d="M-21 -74Q0 -62 21 -74L23 -63Q0 -48 -23 -63Z" fill="#2563a8"/>'
                   '<path d="M9 -60l12 -3 3 30 -12 1Z" fill="#2563a8"/><path d="M11 -42l12 -1M-13 -66l-1 10M1 -63v10" stroke="#e8eef8" stroke-width="2.4"/>'
                   '<path d="M13 -32v5M17 -33v5M21 -33v5" stroke="#1d4f88" stroke-width="1.4"/>')
    out.append('<g transform="translate(0 -96)">')
    inner = head(rnd, False, dark, groom)
    out.append(f'<g style="animation:lick 16s ease-in-out infinite">{inner}</g>' if groom else inner)
    out.append("</g>")
    if groom:
        out.append('<g style="animation:paw 16s linear infinite;opacity:0"><g style="animation:rub 16s ease-in-out infinite">'
                   f'<path d="M13 -42Q30 -56 15 -74" fill="none" stroke="{DARK}" stroke-width="15" stroke-linecap="round"/>'
                   f'<path d="M13 -42Q29 -56 15 -74" fill="none" stroke="{COAT}" stroke-width="12" stroke-linecap="round"/>'
                   '<ellipse cx="12" cy="-77" rx="8.5" ry="7" fill="url(#bib)" transform="rotate(-35 12 -77)"/>'
                   '<path d="M8 -81l3 3M13 -83l1 4" stroke="#b89672" stroke-width="1"/></g></g>')
    return "".join(out)


def sleeping(rnd, scarf):
    out = ['<g style="animation:breathe 4.6s ease-in-out infinite">']
    body = "M-34 -2C-46 -24 -28 -52 6 -54C40 -54 56 -30 50 -10C44 2 20 2 0 1C-14 1 -28 2 -34 -2Z"
    out.append(furry("loaf", body, "url(#coat)", rnd, (6, -24), 330,
                     stripes=f'<path d="M0 -58Q8 -40 2 -28M16 -58Q26 -40 20 -24M32 -52Q42 -36 36 -20M44 -40Q52 -28 48 -14" fill="none" stroke="{STRIPE}" stroke-width="4.5" stroke-linecap="round" opacity=".7"/>'))
    out.append("</g>")
    if scarf:
        out.append('<path d="M-30 -20Q-10 -34 12 -22L10 -10Q-10 -20 -28 -8Z" fill="#2563a8"/>')
    out.append(f'<g transform="translate(-20 -22) rotate(-9) scale(.86)">{head(rnd, True)}</g>')
    out.append('<ellipse cx="-30" cy="-2" rx="10" ry="5" fill="url(#bib)"/><ellipse cx="-9" cy="-1" rx="10" ry="5" fill="url(#bib)"/>')
    wrap = "M48 -13C56 4 26 6 2 3"
    out.append(f'<g style="animation:sway0 7s ease-in-out infinite;transform-origin:48px -13px"><path d="{wrap}" fill="none" stroke="{DARK}" stroke-width="14" stroke-linecap="round"/>'
               f'<path d="{wrap}" fill="none" stroke="{COAT}" stroke-width="11.5" stroke-linecap="round"/>'
               f'<path d="{wrap}" fill="none" stroke="{STRIPE}" stroke-width="11" stroke-dasharray="4 9" opacity=".75"/>'
               f'<path d="M8 3.5L2 3" stroke="{CREAM}" stroke-width="11" stroke-linecap="round"/></g>')
    for i in range(3):
        out.append(f'<g style="animation:zzz 4.2s ease-out {-i * 1.4}s infinite;opacity:0"><text x="0" y="-58" font-size="{11 + i * 3}" font-weight="700" fill="#fff">z</text></g>')
    return "".join(out)


def walking_svg():
    """Yandan görünüm: iki eklemli dört bacak, gerçek kedi yürüyüş sırası."""
    cycle = 1.1
    rnd = random.Random(21)

    def leg(x, y, phase, hind, far):
        col = DARK if far else COAT
        paw = "#cdb08a" if far else CREAM
        up, low, kind = (15, 16, "h") if hind else (14, 16, "f")
        delay = -cycle * (1 - phase)
        anim = f"{cycle}s linear {delay:.3f}s infinite"
        return (f'<g transform="translate({x} {y})"><g style="animation:{kind}up {anim}">'
                f'<path d="M0 0L{-4 if hind else 1} {up}" stroke="{col}" stroke-width="{11 if hind else 8.5}" stroke-linecap="round"/>'
                f'<g transform="translate({-4 if hind else 1} {up})"><g style="animation:{kind}low {anim}">'
                f'<path d="M0 0L{3 if hind else 0} {low}" stroke="{col}" stroke-width="6" stroke-linecap="round"/>'
                f'<ellipse cx="{5 if hind else 2.5}" cy="{low}" rx="5.5" ry="3.4" fill="{paw}"/></g></g></g></g>')

    css = (
        "@keyframes walk{from{transform:translateX(-160px)}to{transform:translateX(960px)}}"
        "@keyframes fup{0%{transform:rotate(-20deg)}65%{transform:rotate(19deg)}82%{transform:rotate(-2deg)}100%{transform:rotate(-20deg)}}"
        "@keyframes flow{0%{transform:rotate(0)}55%{transform:rotate(3deg)}80%{transform:rotate(52deg)}100%{transform:rotate(0)}}"
        "@keyframes hup{0%{transform:rotate(-19deg)}65%{transform:rotate(19deg)}84%{transform:rotate(-8deg)}100%{transform:rotate(-19deg)}}"
        "@keyframes hlow{0%{transform:rotate(0)}55%{transform:rotate(-4deg)}80%{transform:rotate(38deg)}100%{transform:rotate(0)}}"
        "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(1.4px)}}"
        "@keyframes nod{0%,100%{transform:rotate(-1.5deg)}50%{transform:rotate(2deg)}}"
        "@keyframes t0{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(8deg)}}"
        "@keyframes t1{0%,100%{transform:rotate(-12deg)}50%{transform:rotate(16deg)}}"
        ".w{animation:walk 30s linear infinite}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.w{transform:translateX(400px)}}"
    )
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 92" width="900" height="92" role="img" aria-label="Yürüyen tekir kedi">',
           f"<style>{css}</style><defs>{defs()}</defs>",
           '<line x1="0" y1="84" x2="900" y2="84" stroke="#8b949e" stroke-opacity=".35" stroke-width="2"/><g class="w">',
           '<ellipse cx="58" cy="84" rx="52" ry="3.5" fill="#000" opacity=".16"/>',
           leg(33, 52, .5, True, True), leg(80, 52, .75, False, True)]
    # kuyruk
    t2 = f'<path d="M0 0Q-4 -12 6 -20" fill="none" stroke="{COAT}" stroke-width="7" stroke-linecap="round"/><path d="M2 -16L6 -20" stroke="{CREAM}" stroke-width="6.5" stroke-linecap="round"/>'
    out.append(f'<g transform="translate(24 44)"><g style="animation:t0 2.2s ease-in-out infinite">'
               f'<path d="M0 0Q-18 -2 -20 -22" fill="none" stroke="{COAT}" stroke-width="8.5" stroke-linecap="round"/>'
               f'<path d="M0 0Q-18 -2 -20 -22" fill="none" stroke="{STRIPE}" stroke-width="8" stroke-dasharray="3 7" opacity=".7"/>'
               f'<g transform="translate(-20 -22)"><g style="animation:t1 2.2s ease-in-out -1.7s infinite">{t2}</g></g></g></g>')
    out += [leg(36, 52, 0, True, False), leg(83, 52, .25, False, False)]          # gövdenin altından çıkar
    out.append(f'<g style="animation:bob {cycle / 2}s ease-in-out infinite">')
    body = "M22 48C22 36 36 32 50 35C64 36 74 31 86 34C97 38 98 54 88 62C76 68 62 62 50 63C36 66 22 62 22 48Z"
    stripes = f'<path d="M36 28Q40 44 34 54M49 30Q53 44 48 54M62 30Q66 44 61 52M75 28Q79 40 75 48" fill="none" stroke="{STRIPE}" stroke-width="4" stroke-linecap="round" opacity=".75"/>'
    out.append(furry("wbody", body, "url(#coat)", rnd, (58, 48), 260, stripes=stripes))
    out.append('<path d="M42 61Q62 58 84 62Q64 66 42 61Z" fill="url(#bib)"/>')
    out.append(f'<g style="animation:nod {cycle / 2}s ease-in-out infinite;transform-origin:88px 40px">')
    for x in (93, 105):
        out.append(f'<path d="M{x} 19L{x + 3} 3Q{x + 10} 9 {x + 12} 19Z" fill="{COAT}"/><path d="M{x + 3} 17L{x + 4} 9L{x + 9} 17Z" fill="#dd9388"/>')
    face = "M86 30C86 19 94 14 103 14C113 14 119 22 119 29C125 31 125 40 118 42C112 49 98 49 91 44C87 41 86 36 86 30Z"
    out.append(furry("whead", face, "url(#coat)", rnd, (103, 31), 90,
                     stripes=f'<path d="M96 12l2 9M103 11v9M110 13l-2 8M84 32l12 2M85 39l11 -1" stroke="{STRIPE}" stroke-width="2.4" stroke-linecap="round" opacity=".8"/>'))
    out.append('<ellipse cx="117" cy="37" rx="7.5" ry="5.5" fill="url(#bib)"/><path d="M121 32.5h4.5l-2 3.5Z" fill="#c4655f"/>'
               f'<path d="M123 36q0 4 -5 4" fill="none" stroke="{LINE}" stroke-width="1"/>'
               '<ellipse cx="108" cy="28" rx="3.6" ry="3.8" fill="url(#iris)"/><ellipse cx="108.6" cy="28" rx="1.3" ry="3.2" fill="#120c06"/><circle cx="107.3" cy="26.6" r=".9" fill="#fff"/>'
               '<path d="M116 37l20 -4M116 39l21 1M115 41l18 6" stroke="#b9ab97" stroke-width=".6" fill="none"/></g></g>')
    out.append("</g></svg>")
    return "".join(out)


if __name__ == "__main__":
    import pathlib
    pathlib.Path(__file__).resolve().parent.parent.joinpath("assets/cat-walk.svg").write_text(walking_svg(), encoding="utf-8")
