"""Draws the four totals as one picture for the README. No name, no child and no phone is in them."""
import datetime, json, sys, urllib.request

FROM = 'https://script.google.com/macros/s/AKfycbwdR4dxdb-47b0DYYL0j-30L3-BiaFVP0E0_xiyds2xdZX8S5mm-DOYfSDRGdzeXXU/exec'
# numbers our own tests sent on December 29, 2026, before any family was counted
TESTS = {'families': 0, 'shabash': 1559, 'kadam': 38, 'diyas': 0}

with urllib.request.urlopen(FROM, timeout=60) as r:
    got = json.load(r)
n = {k: max(0, int(got[k]) - t) for k, t in TESTS.items()}

STAR = 'M0-17 5.2-6.4 17-5 8.2 3 10.6 14.6 0 8.6-10.6 14.6-8.2 3-17-5-5.2-6.4Z'
ICON = {
    'families': '<path d="M-17 1 0-15 17 1" fill="none" stroke="#ffcb2e" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path d="M-11 1v14h22V1L0-9Z" fill="#fff"/><path d="M-3.500 15V6h7v9Z" fill="#23237e"/>',
    'shabash': f'<path d="{STAR}" fill="#ffcb2e" stroke="#ffcb2e" stroke-width="3" stroke-linejoin="round"/>',
    'kadam': '<g fill="#ff9a2e"><g transform="translate(-9 5) rotate(-8)"><ellipse rx="6" ry="9"/><circle cx="-5" cy="-12" r="2.200"/><circle cx="0" cy="-14" r="2.400"/><circle cx="5" cy="-12" r="2.200"/></g><g transform="translate(10 -1) rotate(8)"><ellipse rx="6" ry="9"/><circle cx="-5" cy="-12" r="2.200"/><circle cx="0" cy="-14" r="2.400"/><circle cx="5" cy="-12" r="2.200"/></g></g>',
    'diyas': '<path d="M0-17C6-9 6-2 0 1-6-2-6-9 0-17Z" fill="#ffcb2e"/><path d="M-18 3H18C16 13 9 16 0 16S-16 13-18 3Z" fill="#e8641b"/>',
}
WORD = {'families': 'phones with Kadam', 'shabash': 'shabash given', 'kadam': 'kadam walked', 'diyas': 'diyas lit'}
if n['families'] == 1:
    WORD['families'] = 'phone with Kadam'


def short(x):
    return f'{x:,}' if x < 100000 else f'{x / 1000:,.0f}K' if x < 1000000 else f'{x / 1000000:.1f}M'


day = datetime.datetime.now(datetime.timezone.utc).strftime('%B %-d, %Y')
font = 'font-family="ui-rounded,\'SF Pro Rounded\',\'Segoe UI\',Roboto,Helvetica,Arial,sans-serif"'
cells = ''.join(
    f'<g transform="translate({100 + i * 200} 0)"><g transform="translate(0 50) scale(1.15)">{ICON[k]}</g>'
    f'<text y="118" font-size="38" font-weight="800" fill="#fff">{short(n[k])}</text>'
    f'<text y="146" font-size="17" fill="#d9dcff">{WORD[k]}</text></g>' for i, k in enumerate(n))
label = ', '.join(f'{n[k]:,} {WORD[k]}' for k in n)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 196" width="800" height="196" role="img" aria-label="{label}. {day}">'
       f'<rect width="800" height="196" rx="22" fill="#23237e"/><g {font} text-anchor="middle">{cells}'
       f'<text x="400" y="180" font-size="13" fill="#aeb4f5">All families together, {day}</text></g></svg>\n')
open(sys.argv[1], 'w').write(svg)
print(label)
