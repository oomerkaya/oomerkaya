#!/usr/bin/env python3
"""Ankara'nın anlık saatine ve havasına göre animasyonlu banner (SVG) üretir."""
import argparse, json, math, random, urllib.request
from datetime import datetime, timedelta, timezone

LAT, LON = 39.93, 32.86
TZ = timezone(timedelta(hours=3))
W, H, GROUND = 900, 360, 300
URL = ("https://api.open-meteo.com/v1/forecast?latitude=39.93&longitude=32.86"
       "&current=temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,"
       "weather_code,cloud_cover,wind_speed_10m"
       "&daily=sunrise,sunset,temperature_2m_max,temperature_2m_min"
       "&timezone=Europe%2FIstanbul&forecast_days=1")


def fetch():
    with urllib.request.urlopen(URL, timeout=30) as r:
        return json.load(r)


def sun_elevation(t):
    """Güneşin ufka göre açısı (derece), yaklaşık."""
    u = t.astimezone(timezone.utc)
    doy = u.timetuple().tm_yday
    decl = math.radians(-23.44) * math.cos(2 * math.pi * (doy + 10) / 365)
    solar = u.hour + u.minute / 60 + LON / 15
    ha = math.radians(15 * (solar - 12))
    lat = math.radians(LAT)
    return math.degrees(math.asin(math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)))


def moon_phase(t):
    """0 = yeni ay, 0.5 = dolunay."""
    new = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    return ((t - new).total_seconds() / 86400 / 29.530588) % 1


def mix(a, b, f):
    f = max(0, min(1, f))
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(pa, pb))


# güneş açısı -> (tepe, orta, ufuk) gökyüzü renkleri
SKY = [(-18, "#050816", "#0b1230", "#182348"), (-8, "#0d1638", "#28356b", "#57517f"),
       (-2, "#253a72", "#7a6296", "#ef8d62"), (5, "#3f6fb5", "#98a9cf", "#ffc57d"),
       (15, "#2f78c9", "#6cb0e8", "#cfe8f7"), (50, "#1c66bd", "#55a3e6", "#bfe2f8")]


def sky_colors(el):
    if el <= SKY[0][0]:
        return SKY[0][1:]
    for (e0, *c0), (e1, *c1) in zip(SKY, SKY[1:]):
        if el <= e1:
            return [mix(a, b, (el - e0) / (e1 - e0)) for a, b in zip(c0, c1)]
    return SKY[-1][1:]


def describe(code):
    table = {0: "Açık", 1: "Az bulutlu", 2: "Parçalı bulutlu", 3: "Kapalı", 45: "Sisli", 48: "Kırağılı sis",
             51: "Hafif çisenti", 53: "Çisenti", 55: "Yoğun çisenti", 56: "Donan çisenti", 57: "Donan çisenti",
             61: "Hafif yağmur", 63: "Yağmurlu", 65: "Kuvvetli yağmur", 66: "Donan yağmur", 67: "Donan yağmur",
             71: "Hafif kar", 73: "Kar yağışlı", 75: "Yoğun kar", 77: "Kar taneleri", 80: "Hafif sağanak",
             81: "Sağanak", 82: "Kuvvetli sağanak", 85: "Kar sağanağı", 86: "Yoğun kar sağanağı",
             95: "Gök gürültülü", 96: "Dolulu fırtına", 99: "Dolulu fırtına"}
    return table.get(code, "Bilinmiyor")


def render(data, now):
    cur, day = data["current"], data["daily"]
    code, temp, wind = cur["weather_code"], cur["temperature_2m"], cur["wind_speed_10m"]
    cloud = cur["cloud_cover"]
    sunrise, sunset = (datetime.fromisoformat(day[k][0]).replace(tzinfo=TZ) for k in ("sunrise", "sunset"))
    rain = code in range(51, 68) or code in (80, 81, 82) or code >= 95
    snow = code in (71, 73, 75, 77, 85, 86)
    fog = code in (45, 48)
    storm = code >= 95
    heavy = code in (55, 65, 67, 75, 82, 86, 95, 96, 99)
    el = sun_elevation(now)
    night = el < -4
    dark = max(0, min(1, (4 - el) / 12))          # 0 gündüz, 1 gece
    overcast = max(0, (cloud - 40) / 60) if not (rain or snow) else max(.75, cloud / 100)
    top, mid, low = sky_colors(el)
    grey = mix("#8793a3", "#161b29", dark)
    top, mid, low = (mix(c, mix(grey, "#000000", k), overcast * .85) for c, k in ((top, .22), (mid, .08), (low, 0)))
    rnd = random.Random(int(now.strftime("%Y%m%d")))
    slant = min(14, wind * .5)

    s = []
    add = s.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-label="Ankara {now:%H:%M}: {describe(code)}, {round(temp)} derece">')
    add("<style>"
        "@keyframes drift{from{transform:translateX(-260px)}to{transform:translateX(1000px)}}"
        f"@keyframes fall{{from{{transform:translate({slant:.1f}px,-60px)}}to{{transform:translate({-slant * 3:.1f}px,330px)}}}}"
        "@keyframes flake{0%{transform:translate(0,-20px)}25%{transform:translate(9px,75px)}50%{transform:translate(-6px,160px)}75%{transform:translate(8px,245px)}100%{transform:translate(-3px,340px)}}"
        "@keyframes twinkle{0%,100%{opacity:.95}50%{opacity:.25}}"
        "@keyframes shoot{0%,90%{opacity:0;transform:translate(0,0)}91%{opacity:1}96%,100%{opacity:0;transform:translate(-190px,85px)}}"
        "@keyframes glow{0%,100%{opacity:.75}50%{opacity:1}}"
        "@keyframes splash{0%{transform:scale(.2);opacity:.9}100%{transform:scale(1.4);opacity:0}}"
        "@keyframes flash{0%,86%,89%,93%,100%{opacity:0}87%{opacity:.75}91%{opacity:.45}}"
        "@keyframes haze{0%,100%{transform:translateX(-50px)}50%{transform:translateX(50px)}}"
        "@keyframes breathe{0%,100%{transform:scale(1,1)}50%{transform:scale(1.025,1.035)}}"
        "@keyframes tail{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(11deg)}}"
        "@keyframes blink{0%,93%,100%{transform:scaleY(1)}95.5%{transform:scaleY(.08)}}"
        "@keyframes ear{0%,88%,96%,100%{transform:rotate(0)}91%{transform:rotate(-11deg)}93%{transform:rotate(3deg)}}"
        "@keyframes look{0%,30%,100%{transform:translateX(0)}38%,55%{transform:translateX(-1.8px)}65%,85%{transform:translateX(1.8px)}}"
        "@keyframes zzz{0%{opacity:0;transform:translate(0,0)}25%{opacity:.95}100%{opacity:0;transform:translate(20px,-38px)}}"
        "@keyframes blinker{0%,45%{opacity:1}55%,100%{opacity:.15}}"
        "text{font-family:'Segoe UI',-apple-system,Helvetica,Arial,sans-serif}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")

    def lg(i, stops, x2=0, y2=1):
        add(f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">' +
            "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>")

    def rg(i, stops, extra=""):
        add(f'<radialGradient id="{i}" {extra}>' +
            "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</radialGradient>")

    low_sun = max(0, 1 - abs(el - 2) / 10)
    cloud_col = mix(mix("#ffffff", "#ffc7a0", low_sun * .7), "#3d4763", dark * .85)
    if rain or storm:
        cloud_col = mix(cloud_col, "#5b6575", .55)
    add("<defs>")
    lg("sky", [(0, top, 1), (.55, mid, 1), (1, low, 1)])
    rg("puff", [(0, cloud_col, .95), (.6, cloud_col, .7), (1, cloud_col, 0)])
    rg("halo", [(0, "#fff6c8", .95), (.25, "#ffd97a", .5), (1, "#ffb347", 0)])
    rg("sun", [(0, "#fffef2", 1), (.7, "#ffe27a", 1), (1, mix("#ffc23d", "#ff6b35", low_sun), 1)])
    rg("mhalo", [(0, "#dfe8ff", .45), (1, "#dfe8ff", 0)])
    rg("lamp", [(0, "#ffd58a", .8), (1, "#ffb347", 0)])
    lg("mist", [(0, "#dfe6ee", 0), (.5, "#dfe6ee", .7), (1, "#dfe6ee", 0)])
    lg("wall", [(0, mix("#8c7568", "#2b2533", dark), 1), (1, mix("#5d4b45", "#15121d", dark), 1)])
    lg("fur", [(0, "#f7b25f", 1), (.55, "#e8903b", 1), (1, "#b9631f", 1)], 1, 1)
    lg("card", [(0, "#0d1428", .66), (1, "#0d1428", .46)])
    add(f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs><g clip-path="url(#clip)">')
    add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

    # yıldızlar
    clear = 1 - min(1, overcast + (.5 if fog else 0))
    if dark > .3 and clear > .05:
        add(f'<g opacity="{dark * clear:.2f}" fill="#fff">')
        for _ in range(130):
            add(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 210):.0f}" r="{rnd.choice([.5, .6, .8, 1, 1.5])}" '
                f'style="animation:twinkle {rnd.uniform(2, 5):.1f}s ease-in-out {-rnd.uniform(0, 5):.1f}s infinite"/>')
        add('<g style="animation:shoot 11s ease-in infinite;opacity:0"><path d="M640 34l34-15" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/></g></g>')

    # güneş / ay
    def arc(f):
        return 330 + f * 540, 215 - math.sin(math.pi * f) * 165

    if el > -3:
        f = max(0, min(1, (now - sunrise) / (sunset - sunrise)))
        x, y = arc(f)
        add(f'<g transform="translate({x:.0f} {y:.0f})" opacity="{max(.12, 1 - overcast * 1.1):.2f}">'
            '<circle r="80" fill="url(#halo)" style="animation:glow 5s ease-in-out infinite"/><circle r="24" fill="url(#sun)"/></g>')
    else:
        nstart = sunset if now >= sunset else sunset - timedelta(days=1)
        nend = sunrise if now < sunrise else sunrise + timedelta(days=1)
        x, y = arc(max(.04, min(.96, (now - nstart) / (nend - nstart))))
        p = moon_phase(now)
        r, k = 22, math.cos(2 * math.pi * p) * 22
        wax = p < .5
        lit = (f"M0 {-r}A{r} {r} 0 0 {1 if wax else 0} 0 {r}"
               f"A{abs(k):.1f} {r} 0 0 {(0 if k > 0 else 1) if wax else (1 if k > 0 else 0)} 0 {-r}Z")
        add(f'<g transform="translate({x:.0f} {y:.0f})" opacity="{max(.15, 1 - overcast):.2f}"><circle r="62" fill="url(#mhalo)"/>'
            f'<circle r="{r}" fill="#8e9abc" opacity=".22"/><path d="{lit}" fill="#f3f0dc"/>'
            '<g fill="#b9b59f" opacity=".35"><circle cx="7" cy="-6" r="4"/><circle cx="10" cy="8" r="2.6"/><circle cx="-6" cy="5" r="3"/></g></g>')

    # bulutlar (rüzgâr hızlandırır)
    speed = 90 / (1 + wind / 14)
    for i in range(round(cloud / 100 * 9) + (3 if rain or snow else 0) + (1 if cloud > 5 else 0)):
        sc = rnd.uniform(.55, 1.35)
        dur = speed * rnd.uniform(.8, 1.5) / sc
        add(f'<g transform="translate(0 {rnd.uniform(5, 120):.0f})"><g style="animation:drift {dur:.0f}s linear {-rnd.uniform(0, dur):.1f}s infinite">'
            f'<g transform="scale({sc:.2f})" fill="url(#puff)">'
            '<ellipse cx="60" cy="42" rx="70" ry="24"/><ellipse cx="50" cy="30" rx="34" ry="30"/><ellipse cx="90" cy="22" rx="40" ry="34"/>'
            '<ellipse cx="125" cy="38" rx="52" ry="23"/></g></g></g>')

    # uzak tepeler
    far = mix(mix("#7895ad", low, .35), "#0f1631", dark * .85)
    add(f'<path d="M0 262C90 216 160 232 240 244S390 196 480 222 640 252 720 224 850 214 900 232V{H}H0Z" fill="{far}"/>')

    # orta plan: Anıtkabir, Kocatepe, Atakule
    midc = mix(mix("#5f7890", low, .2), "#111a36", dark * .85)
    add(f'<g fill="{midc}">')
    add('<path d="M300 300V262Q390 230 480 262V300Z"/>')                      # Anıttepe
    add('<path d="M345 224h90v5h-90zM348 248h84v8h-84z"/>')                  # Anıtkabir
    add("".join(f'<rect x="{352 + i * 8.6:.1f}" y="229" width="3.6" height="19"/>' for i in range(10)))
    add('<path d="M540 300v-44h70v44zM548 256q27-42 54 0z"/>')               # Kocatepe
    add("".join(f'<path d="M{x} 300V190l3-18 3 18V300z"/><rect x="{x - 2}" y="214" width="10" height="3"/>' for x in (526, 618)))
    add('<path d="M668 300 675 184h8l7 116z"/><ellipse cx="679" cy="176" rx="27" ry="15"/><ellipse cx="679" cy="162" rx="15" ry="9"/>'
        '<rect x="677.5" y="122" width="3" height="34"/></g>')
    add('<circle cx="679" cy="121" r="2.2" fill="#ff4d4d" style="animation:blinker 1.8s infinite"/>')

    # ön plan binalar ve pencereler
    city = random.Random(5)
    near = mix(mix("#3f5268", low, .12), "#0a0f22", dark * .85)
    x = -6
    lights = .46 if night else (.2 if dark > .2 or rain or snow else 0)
    while x < W:
        bw, bh = city.randint(32, 62), city.randint(24, 58)
        if 300 < x + bw / 2 < 640:
            bh = city.randint(14, 30)                                        # anıtların önü açık kalsın
        y = GROUND - bh
        add(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh + 2}" fill="{near}"/>')
        for wx in range(x + 6, x + bw - 7, 11):
            for wy in range(y + 7, GROUND - 8, 13):
                v = city.random()
                if v < lights:
                    flick = f' style="animation:glow {3 + v * 9:.1f}s ease-in-out infinite"' if v < .12 else ""
                    add(f'<rect x="{wx}" y="{wy}" width="5" height="7" rx="1" fill="{"#ffd98a" if v > .06 else "#bfe0ff"}"{flick}/>')
                else:
                    add(f'<rect x="{wx}" y="{wy}" width="5" height="7" rx="1" fill="#fff" opacity=".1"/>')
        if snow:
            add(f'<rect x="{x - 1}" y="{y - 3}" width="{bw + 2}" height="5" rx="2.5" fill="#eef5ff"/>')
        x += bw + city.randint(1, 5)

    # duvar
    add(f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="url(#wall)"/>')
    for row, yy in enumerate((309, 326, 343)):
        for bx in range(-40 + row % 2 * 27, W, 54):
            add(f'<rect x="{bx}" y="{yy}" width="51" height="14" rx="2" fill="#fff" opacity="{city.uniform(.03, .1):.2f}"/>')
    add(f'<rect y="{GROUND - 3}" width="{W}" height="9" rx="2" fill="{"#f2f7ff" if snow else mix("#b39d8d", "#4a4156", dark)}"/>')

    # sokak lambası
    add('<g transform="translate(858 300)"><path d="M0 0V-92q0-10-14-10" fill="none" stroke="#232433" stroke-width="5"/>')
    if dark > .3 or fog or storm:
        add('<circle cx="-18" cy="-98" r="46" fill="url(#lamp)" style="animation:glow 4s ease-in-out infinite"/>')
    add(f'<path d="M-27-103h18l-3 10h-12z" fill="{"#ffe3a3" if dark > .3 else "#c9ced8"}" stroke="#232433" stroke-width="2"/></g>')

    if fog:
        for yy, d in ((165, 19), (225, 27), (275, 23)):
            add(f'<g style="animation:haze {d}s ease-in-out infinite"><rect x="-100" y="{yy}" width="1100" height="70" fill="url(#mist)"/></g>')
    add(cat(night and not (rain or storm), rain, snow or temp <= 3))
    if rain:
        add('<g stroke="#cfe6ff" stroke-linecap="round">')
        for i in range(190 if heavy else 110):
            depth = rnd.random()
            d = 1.05 - depth * .55
            px = rnd.uniform(-20, W + 60)
            ln = 9 + depth * 13
            add(f'<line x1="{px:.0f}" y1="0" x2="{px - ln * slant / 90:.1f}" y2="{ln:.0f}" stroke-width="{.6 + depth:.1f}" opacity="{.25 + depth * .5:.2f}" '
                f'style="animation:fall {d:.2f}s linear {-rnd.uniform(0, d):.2f}s infinite"/>')
        add('</g><g fill="none" stroke="#dcefff" stroke-width="1">')
        for _ in range(30):
            add(f'<g transform="translate({rnd.uniform(0, W):.0f} {rnd.uniform(298, 356):.0f})"><ellipse rx="7" ry="2.2" '
                f'style="animation:splash {rnd.uniform(.6, 1.1):.2f}s ease-out {-rnd.random():.2f}s infinite"/></g>')
        add("</g>")
    if snow:
        add('<g fill="#fff">')
        for _ in range(210 if heavy else 130):
            depth = rnd.random()
            d = 11 - depth * 6
            add(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="0" r="{.8 + depth * 2.4:.1f}" opacity="{.4 + depth * .55:.2f}" '
                f'style="animation:flake {d:.1f}s linear {-rnd.uniform(0, d):.1f}s infinite"/>')
        add("</g>")
    if storm:
        add(f'<g style="animation:flash 7s linear infinite;opacity:0"><rect width="{W}" height="{H}" fill="#dfe8ff" opacity=".6"/>'
            '<path d="M560 40l-30 70h24l-38 90 76-106h-28l30-54z" fill="#fffbe0"/></g>')

    # isim ve bilgi kartı
    add('<g fill="#fff" stroke="#0d1428" stroke-opacity=".55" stroke-width="4" paint-order="stroke" stroke-linejoin="round">'
        '<text x="28" y="48" font-size="34" font-weight="700">Ömer Faruk Kaya</text>'
        '<text x="29" y="72" font-size="14" font-weight="600">Gazi Üniversitesi · Yönetim Bilişim Sistemleri</text></g>')
    tmax, tmin = day["temperature_2m_max"][0], day["temperature_2m_min"][0]
    add('<g transform="translate(28 92)" fill="#fff"><rect width="262" height="112" rx="14" fill="url(#card)" stroke="#fff" stroke-opacity=".2"/>'
        f'<circle cx="19" cy="21" r="4" fill="#4ade80" style="animation:glow 2s infinite"/><text x="30" y="25.5" font-size="12" font-weight="600" opacity=".85">ANKARA · {now:%d.%m.%Y %H:%M}</text>'
        f'<text x="15" y="68" font-size="38" font-weight="700">{round(temp)}°</text>'
        f'<text x="98" y="51" font-size="15" font-weight="600">{describe(code)}</text>'
        f'<text x="98" y="69" font-size="12" opacity=".8">Hissedilen {round(cur["apparent_temperature"])}° · {round(tmax)}°/{round(tmin)}°</text>'
        f'<text x="15" y="89" font-size="11.5" opacity=".8">Nem %{round(cur["relative_humidity_2m"])} · Rüzgâr {round(wind)} km/sa</text>'
        f'<text x="15" y="104" font-size="11.5" opacity=".8">Gün doğumu {sunrise:%H:%M} · Gün batımı {sunset:%H:%M}</text></g>')
    add("</g></svg>")
    return "".join(s)


def cat(asleep, umbrella, scarf):
    dark = 'fill="#8f4a16"'
    p = ['<g transform="translate(770 299)"><ellipse cy="1" rx="47" ry="5" fill="#000" opacity=".28"/>']
    if umbrella:
        p.append('<g><path d="M-36-42V-148" stroke="#3b3b48" stroke-width="3"/>'
                 '<path d="M-104-138Q-92-190-36-192T32-138q-17-11-34 0-17-11-34 0-17-11-34 0-17-11-34 0Z" fill="#d7263d"/>'
                 '<path d="M-36-192Q-70-176-70-139M-36-192Q-2-176-2-139M-36-192V-139" fill="none" stroke="#8e1426" stroke-width="1.5"/>'
                 '<path d="M-36-192v-8" stroke="#3b3b48" stroke-width="3"/></g>')
    # kuyruk
    p.append('<g transform="translate(24 -12)"><g style="animation:tail 3.2s ease-in-out infinite">'
             '<path d="M0 0C28 10 50-4 47-30c-2-16 3-24 10-28" fill="none" stroke="#d9802f" stroke-width="12" stroke-linecap="round"/>'
             '<path d="M41-6l8 6M46-24l11 2M48-42l10 5" stroke="#8f4a16" stroke-width="4" stroke-linecap="round"/>'
             '<path d="M53-54q1-2 4-4" stroke="#fff0d8" stroke-width="11" stroke-linecap="round"/></g></g>')
    # gövde
    p.append(f'<g style="animation:breathe {4.5 if asleep else 3}s ease-in-out infinite">'
             '<path d="M-28 0C-38-22-27-52-14-66h28C27-52 38-22 28 0Z" fill="url(#fur)"/>'
             '<path d="M0-62c-13 6-17 30-12 58h24C17-32 13-56 0-62Z" fill="#fff0d8"/>'
             f'<path d="M-29-30q9 1 13 6-8 0-14 3ZM-28-16q8 0 12 5l-13 2ZM29-30q-9 1-13 6 8 0 14 3ZM28-16q-8 0-12 5l13 2Z" {dark}/></g>')
    # arka ve ön patiler
    p.append('<ellipse cx="-24" cy="-5" rx="12" ry="7" fill="#c9742b"/><ellipse cx="24" cy="-5" rx="12" ry="7" fill="#c9742b"/>'
             '<path d="M-14-36V-7M14-36V-7" stroke="#e8903b" stroke-width="10" stroke-linecap="round"/>'
             '<g fill="#fff0d8"><ellipse cx="-13" cy="-4" rx="10" ry="6"/><ellipse cx="13" cy="-4" rx="10" ry="6"/></g>'
             '<path d="M-16-3v4M-10-3v4M10-3v4M16-3v4" stroke="#c9a57c" stroke-width="1.2"/>')
    # baş
    p.append('<g transform="translate(0 -80)">')
    for side, delay in ((-1, 0), (1, -2.3)):
        p.append(f'<g transform="scale({side} 1)"><g style="animation:ear 6s linear {delay}s infinite;transform-origin:16px -12px">'
                 '<path d="M7-20Q22-38 27-37q4 14-1 29Z" fill="#e8903b"/><path d="M13-20Q21-30 24-30q2 9-1 17Z" fill="#f4a9a0"/></g></g>')
    p.append('<path d="M-31 3C-31-15-17-25 0-25S31-15 31 3c0 7-4 9-2 13-8 0-13 9-29 9s-21-9-29-9c2-4-2-6-2-13Z" fill="url(#fur)"/>'
             f'<path d="M-9-23l3 11 3-11ZM-2-24l2 14 2-14ZM3-23l3 11 3-11ZM-31-1l13 3-12 3ZM31-1l-13 3 12 3Z" {dark}/>'
             '<ellipse cx="-7" cy="12" rx="10" ry="8" fill="#fff0d8"/><ellipse cx="7" cy="12" rx="10" ry="8" fill="#fff0d8"/>'
             '<path d="M-4 6h8L0 11Z" fill="#c2575b"/><path d="M0 11v3q-4 5-8 1M0 14q4 5 8 1" fill="none" stroke="#6b3a20" stroke-width="1.3" stroke-linecap="round"/>'
             '<path d="M-13 10-43 5M-13 14-42 16M-12 17-36 25M13 10 43 5M13 14 42 16M12 17 36 25" stroke="#fff8ec" stroke-width=".9" opacity=".9"/>')
    if asleep:
        p.append('<path d="M-20-2q7 6 14 0M6-2q7 6 14 0" fill="none" stroke="#3d2111" stroke-width="2" stroke-linecap="round"/>')
    else:
        for ex in (-13, 13):
            p.append(f'<g transform="translate({ex} -2)"><g style="animation:blink 5s linear infinite">'
                     '<ellipse rx="7" ry="7.6" fill="#b9d94a" stroke="#4a2a12" stroke-width="1.2"/>'
                     '<g style="animation:look 9s ease-in-out infinite"><ellipse rx="2.6" ry="6" fill="#17100a"/><circle cx="-1.4" cy="-3" r="1.6" fill="#fff"/></g></g></g>')
    p.append("</g>")
    if scarf:
        p.append('<path d="M-22-62q22 12 44 0l2 10q-24 13-48 0Z" fill="#2563a8"/><path d="M10-52l13 1-2 27-12-2Z" fill="#2563a8"/>'
                 '<path d="M10-32l12 2M-14-55v9M2-52v10" stroke="#e8eef8" stroke-width="2.5"/>')
    if asleep:
        for i in range(3):
            p.append(f'<g style="animation:zzz 3.6s ease-out {-i * 1.2}s infinite;opacity:0"><text x="30" y="-108" font-size="{11 + i * 3}" font-weight="700" fill="#fff">z</text></g>')
    p.append("</g>")
    return "".join(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist/sky.svg")
    ap.add_argument("--data", help="test için yerel JSON dosyası")
    ap.add_argument("--now", help="test için ISO tarih (Türkiye saati)")
    a = ap.parse_args()
    data = json.load(open(a.data)) if a.data else fetch()
    now = datetime.fromisoformat(a.now).replace(tzinfo=TZ) if a.now else datetime.now(TZ)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(render(data, now))


if __name__ == "__main__":
    main()
