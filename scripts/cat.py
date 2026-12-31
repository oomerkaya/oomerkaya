"""Banner'daki sevimli kedi: oturan, uyuyan, şemsiyeli ve atkılı halleri."""

CSS = (
    "@keyframes breathe{0%,100%{transform:scale(1,1)}50%{transform:scale(1.025,1.035)}}"
    "@keyframes tail{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(11deg)}}"
    "@keyframes blink{0%,93%,100%{transform:scaleY(1)}95.5%{transform:scaleY(.08)}}"
    "@keyframes ear{0%,88%,96%,100%{transform:rotate(0)}91%{transform:rotate(-11deg)}93%{transform:rotate(3deg)}}"
    "@keyframes look{0%,30%,100%{transform:translateX(0)}38%,55%{transform:translateX(-1.8px)}65%,85%{transform:translateX(1.8px)}}"
    "@keyframes zzz{0%{opacity:0;transform:translate(0,0)}25%{opacity:.95}100%{opacity:0;transform:translate(20px,-38px)}}"
)


def defs():
    return ('<linearGradient id="fur" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7b25f"/><stop offset=".55" stop-color="#e8903b"/><stop offset="1" stop-color="#b9631f"/></linearGradient>')


def draw(asleep, umbrella, scarf):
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
