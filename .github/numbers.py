"""Draws the totals of all families as one picture for the README, and writes them down for the app and the website. No name, no child and no phone is in them."""
import datetime, json, math, os, sys, urllib.request, zoneinfo

FROM = 'https://script.google.com/macros/s/AKfycbwdR4dxdb-47b0DYYL0j-30L3-BiaFVP0E0_xiyds2xdZX8S5mm-DOYfSDRGdzeXXU/exec'
# numbers our own tests sent on December 29, 2026, before any family was counted
TESTS = {'families': 0, 'shabash': 1559, 'kadam': 38, 'diyas': 0}

with urllib.request.urlopen(os.environ.get('TOTALS_FROM', FROM), timeout=60) as r:
    got = json.load(r)
n = {k: max(0, int(got[k]) - t) for k, t in TESTS.items()}

STAR = 'M0-17 5.2-6.4 17-5 8.2 3 10.6 14.6 0 8.6-10.6 14.6-8.2 3-17-5-5.2-6.4Z'
ICON = {
    'families': '<path d="M-17 1 0-15 17 1" fill="none" stroke="#ffcb2e" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path d="M-11 1v14h22V1L0-9Z" fill="#fff"/><path d="M-3.500 15V6h7v9Z" fill="#23237e"/>',
    'shabash': f'<path d="{STAR}" fill="#ffcb2e" stroke="#ffcb2e" stroke-width="3" stroke-linejoin="round"/>',
    'kadam': '<g fill="#ff9a2e"><g transform="translate(-9 5) rotate(-8)"><ellipse rx="6" ry="9"/><circle cx="-5" cy="-12" r="2.200"/><circle cx="0" cy="-14" r="2.400"/><circle cx="5" cy="-12" r="2.200"/></g><g transform="translate(10 -1) rotate(8)"><ellipse rx="6" ry="9"/><circle cx="-5" cy="-12" r="2.200"/><circle cx="0" cy="-14" r="2.400"/><circle cx="5" cy="-12" r="2.200"/></g></g>',
    'diyas': '<path d="M0-17C6-9 6-2 0 1-6-2-6-9 0-17Z" fill="#ffcb2e"/><path d="M-18 3H18C16 13 9 16 0 16S-16 13-18 3Z" fill="#e8641b"/>',
}
WORD = {'families': 'parents took this step', 'shabash': 'shabash given', 'kadam': 'kadam walked', 'diyas': 'diyas lit'}
if n['families'] == 1:
    WORD['families'] = 'parent took this step'
if n['diyas'] == 1:
    WORD['diyas'] = 'diya lit'
VIRTUES = {'sanjam': 'Sanjam', 'daya': 'Daya', 'santokh': 'Santokh', 'dharam': 'Dharam', 'nimrata': 'Nimrata'}
hearts = {k: max(0, int(got['hearts'].get(k, 0))) for k in VIRTUES} if isinstance(got.get('hearts'), dict) else None
HEART = 'M50 91C19 70 5 53 5 33 5 17 17 6 31 6c8 0 15 4 19 11C54 10 61 6 69 6c14 0 26 11 26 27C95 53 81 70 50 91Z'


def short(x):
    return f'{x:,}' if x < 1000000 else f'{x / 1000000:.1f}M'


def heart(k, x):
    """the same heart as in the app. It gets fuller with every good deed, and is never full"""
    f = min(.94, .2 + .115 * math.log10(x + 1)) if x else 0
    y, c = 92 - 86 * f, '#5c0716' if f > .55 else '#a31a30'
    # two soft waves that pass each other, so the red floats like water
    wave = lambda up, fill, a, b, sec: (f'<path d="M-60 {y - up:.1f}q15-9 30 0t30 0 30 0 30 0 30 0 30 0 30 0V116H-60Z" fill="{fill}">'
                                        f'<animateTransform attributeName="transform" type="translate" from="{a} 0" to="{b} 0" dur="{sec}s" repeatCount="indefinite"/></path>')
    red = f'<g clip-path="url(#h)">{wave(1.5, "#ff9aa0", 60, 0, 7)}{wave(0, "url(#red)", 0, 60, 5)}</g>' if f else ''
    return (f'<path d="{HEART}" fill="#ffe3de"/>{red}<path d="{HEART}" fill="none" stroke="#e0263f" stroke-width="5" stroke-linejoin="round"/>'
            '<path d="M18 34c-1-10 5-16 13-17" stroke="#fff" stroke-width="6" stroke-linecap="round" fill="none"/>'
            f'<g fill="none" stroke="{c}" stroke-width="3.600" stroke-linecap="round"><path d="M31 45q5-6 10 0M59 45q5-6 10 0M42 55q8 8 16 0"/></g>'
            '<g fill="#ff8f8f" opacity=".7"><circle cx="27" cy="54" r="5"/><circle cx="73" cy="54" r="5"/></g>')


now = datetime.datetime.now(datetime.timezone.utc)
east = now.astimezone(zoneinfo.ZoneInfo('America/New_York'))
when = east.strftime('Last counted %B %-d, %Y, at %-I:%M %p Eastern Time')
font = 'font-family="ui-rounded,\'SF Pro Rounded\',\'Segoe UI\',Roboto,Helvetica,Arial,sans-serif"'
top = 112
cells = ''.join(
    f'<g transform="translate({122 + i * 186} {top})"><g transform="translate(0 40) scale(1.7)">{ICON[k]}</g>'
    f'<text y="136" font-size="{min(52, 280 // len(short(n[k])))}" font-weight="800" fill="#fff">{short(n[k])}</text>'
    f'<text y="166" font-size="18" font-weight="600" fill="#e3e6ff">{WORD[k]}</text></g>' for i, k in enumerate(n))
H = top + 196
row = ''
if hearts:
    row = (f'<path d="M60 {H}H740" stroke="#fff" stroke-opacity=".2"/><text x="400" y="{H + 44}" font-size="24" font-weight="800" fill="#ffe27a">Five hearts, grown in every home</text>'
           + ''.join(f'<g transform="translate({120 + i * 140} {H + 64})"><g transform="translate(-42 0) scale(.84)">{heart(k, x)}</g>'
                     f'<text y="112" font-size="30" font-weight="800" fill="#fff">{short(x)}</text><text y="136" font-size="18" font-weight="600" fill="#e3e6ff">{VIRTUES[k]}</text></g>'
                     for i, (k, x) in enumerate(hearts.items())))
    H += 222
H += 48
label = ', '.join(f'{n[k]:,} {WORD[k]}' for k in n) + (', hearts grown: ' + ', '.join(f'{VIRTUES[k]} {x:,}' for k, x in hearts.items()) if hearts else '')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {H}" width="800" height="{H}" role="img" aria-label="Our Kadam Sangat, all families who use Kadam: {label}. {when}">'
       f'<defs><clipPath id="r"><rect width="800" height="{H}" rx="28"/></clipPath><clipPath id="h"><path d="{HEART}"/></clipPath>'
       '<linearGradient id="red" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#d5122f"/><stop offset="1" stop-color="#ff4d5e"/></linearGradient>'
       '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#18246f"/><stop offset=".55" stop-color="#2f3290"/><stop offset="1" stop-color="#1b2a7a"/></linearGradient></defs>'
       f'<g clip-path="url(#r)"><rect width="800" height="{H}" fill="url(#sky)"/>'
       f'<g {font} text-anchor="middle"><text x="400" y="54" font-size="34" font-weight="800" fill="#ffe27a">Our Kadam Sangat</text><text x="400" y="84" font-size="19" font-weight="600" fill="#e3e6ff">All families who use Kadam</text>{cells}{row}'
       f'<text x="400" y="{H - 22}" font-size="16" font-weight="600" fill="#cdd2fb">{when}</text></g></g></svg>\n')
open(sys.argv[1], 'w').write(svg)
# the same totals for the app and the website
if len(sys.argv) > 2:
    json.dump({**n, **({'hearts': hearts} if hearts else {}), 'at': now.isoformat(timespec='seconds')}, open(sys.argv[2], 'w'))
print(label)
