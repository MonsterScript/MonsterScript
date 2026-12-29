"""Draw twelve seven-day totals as a little night garden. No network or packages."""

from datetime import date
from math import sqrt
from random import Random


DEFS = """
<defs>
  <clipPath id="frame"><rect width="1080" height="262" rx="20"/></clipPath>
  <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#062b30"/><stop offset=".45" stop-color="#064c44"/>
    <stop offset="1" stop-color="#409261"/>
  </linearGradient>
  <radialGradient id="light">
    <stop stop-color="#fcff9c" stop-opacity=".55"/>
    <stop offset="1" stop-color="#def784" stop-opacity="0"/>
  </radialGradient>
  <g id="fly">
    <circle r="13" fill="url(#light)"/><path d="M-2-2h4v4h-4z" fill="#ffffac"/>
  </g>
  <g id="leaf">
    <path fill="#063e35" d="M0 0h7v-4h8v-4h5v-7h3v-8H10v3H4v4H0Z"/>
    <path fill="#6bcf51" d="M0-3h6v-4h8v-4h4v-5h3v-5H10v3H5v4H0Z"/>
    <path fill="#c5ef62" d="M0-10v-5h4v-4h5v-3h12v4H11v3H6v5Z"/>
    <path fill="#2c9747" d="M0-3v-5h5v-4h5v-3h5v3h-4v4H7v4Z"/>
  </g>
  <g id="bud">
    <path fill="#2e9944" d="M-10-3h20v10H6v5H-6V7h-4Z"/>
    <path fill="#b3de45" d="M-8-7h4v-4h8v4h4V4H4v3h-8V4h-4Z"/>
    <path fill="#fcff9a" d="M-7-7h4v-3h5v4h-5v6h-4Z"/>
  </g>
  <g id="daisy">
    <path d="M-7-21H7v5h5v5h7v4h4V7h-4v4h-8v6H6v5H-6v-5h-5v-6h-8V7h-4V-7h4v-4h7v-5h5Z" fill="currentColor"/>
    <path fill="#fff" opacity=".75" d="M-7-20H7v4H-3v6h-4ZM-18-10h6v4h-6v6h-4v-6h4ZM12-10h6v4h-6Z"/>
    <path fill="#ac4736" opacity=".27" d="M-22 1h4v5h8v5h-8V7h-4ZM22 1v6h-4v4h-8V6h8V1ZM-10 12h5v5H6v-5h5v6H6v4H-6v-4h-4Z"/>
    <path fill="#df6c31" d="M-6-8H6v4h4V6H6v4H-6V6h-4V-4h4Z"/>
    <path fill="#ffb431" d="M-6-9H6v4h4V3H5v4H-5V3h-5v-8h4Z"/>
    <path fill="#fff593" d="M-6-8h9v4h-5v5h-5v-6h1Z"/>
  </g>
  <g id="tulip">
    <path fill="currentColor" d="M-17-18h6v4h5v4h3v-6h6v6h3v-4h5v-4h6V4h-4v6H8v4H-8v-4h-5V4h-4Z"/>
    <path fill="#fff9db" opacity=".77" d="M-16-16h5v5h4v6h-4v6h-5ZM10-13h5v5h-5Z"/>
    <path fill="#a63142" opacity=".34" d="M17-8V5h-4v6H8v4H-8v-4h-5V6h15V2h5V-3h6v-5Z"/>
  </g>
  <g id="star"><path d="M-2-7h4v5h5v4H2v5h-4V2h-5v-4h5Z" fill="#ffef91"/></g>
</defs>
<style>
  text{font-family:Consolas,Menlo,'Liberation Mono',monospace}
  @keyframes rise{0%,100%{opacity:.25;transform:translate(0,4px)}50%{opacity:1;transform:translate(7px,-9px)}}
  @keyframes sway{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(3deg)}}
  .firefly{animation:rise 4s ease-in-out infinite}
  .plant{animation:sway 6s ease-in-out infinite}
  @media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def use(icon, x=0, y=0, scale=1):
    return f'<use xlink:href="#{icon}" transform="translate({x} {y}) scale({scale})"/>'


def landscape():
    rng = Random(7)
    parts = ['<rect width="1080" height="262" fill="url(#sky)"/>']
    for _ in range(64):
        x, y = rng.randrange(1080), rng.randrange(60, 160)
        size = rng.choice([2, 3, 3, 4])
        parts.append(f'<path fill="#a1fad1" opacity=".5" d="M{x} {y}h{size}v{size}h-{size}Z"/>')

    # Overlapping silhouettes of distant hills and bushes.
    for depth, color in enumerate(('#146050', '#0a5645', '#064537')):
        level = 130 + depth * 23
        path = f'M0 228V{level}'
        y = level
        for x in range(0, 1080, 15):
            y = min(level + 17, max(level - 23, y + rng.choice((-9, -6, 0, 3, 6, 9))))
            path += f'h15V{y}'
        parts.append(f'<path fill="{color}" d="{path}V228Z"/>')

    for i in range(16):
        x, y = rng.randrange(22, 1058), rng.randrange(75, 177)
        shape = use('star' if i % 4 == 0 else 'fly')
        parts.append(f'<g transform="translate({x} {y})"><g class="firefly" '
                     f'style="animation-delay:-{rng.randrange(40)/10}s">{shape}</g></g>')

    parts.append('<path fill="#042f2d" d="M0 204H1080V262H0Z"/>')
    parts.append('<path fill="#258546" d="M0 199H1080V212H0Z"/>')
    for color, y in [('#c1ec60', 198), ('#60bd49', 203), ('#116343', 210)]:
        blades = []
        for x in range(0, 1080, 6):
            length = rng.randrange(1, 4) * 3
            blades.append(f'M{x} {y}v-{length}h6v{length + 3}Z')
        parts.append(f'<path fill="{color}" d="{"".join(blades)}"/>')
    return ''.join(parts)


def plant(index, count, peak):
    # Use a square-root scale so a quiet week can still sprout.
    if not count:
        return '<path fill="#be834d" d="M-10-3h5v-5H6v5h5v6h-21Z"/>'
    ratio = sqrt(count / peak)
    h = 12 + round(89 * ratio)
    stem = f'<path fill="#399747" d="M-5 0V-{h}H5V0Z"/><path fill="#9ddd41" d="M-4 0V-{h}h4V0Z"/>'
    leaves = []
    for j, y in enumerate(range(3, h - 4, 21)):
        direction = -1 if (index + j) % 2 else 1
        scale = min(1.32, (h - y) / 24)
        leaves.append(f'<g transform="translate(0 -{y}) scale({direction} 1)">{use("leaf", scale=round(scale, 2))}</g>')

    flower = ''
    if count > 4:
        kind = 'bud' if count < 16 else 'tulip' if count < 38 else 'daisy'
        colors = ['#fffce4', '#ff9f91', '#ffd84e', '#fbffec', '#ffb0d0', '#ffa177']
        color = colors[index % len(colors)]
        if count == peak:
            color = '#ffdb40'
            flower += use('star', 27, -h - 21) + use('star', -27, -h + 9, .65)
        flower += f'<g color="{color}">{use(kind, 0, -h, round(.69 + .55 * ratio, 2))}</g>'
    return f'<g class="plant" style="animation-delay:-{index * 1.3 % 6:.1f}s">{stem}{"".join(leaves)}{flower}</g>'


def render(days):
    """days contains 84 ordered ISO date and public contribution count pairs."""
    if len(days) != 84:
        raise ValueError("Expected exactly twelve weeks")
    totals = [sum(n for _, n in days[i:i+7]) for i in range(0, 84, 7)]
    start, end = (date.fromisoformat(days[i][0]) for i in (0, -1))
    interval = f'{start:%d %b} – {end:%d %b}'
    total = sum(totals)
    desc = (f'{days[0][0]} through {days[-1][0]}. {total} contributions. '
            f'Weekly totals, oldest first: {", ".join(map(str, totals))}.')
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="1080" height="262" viewBox="0 0 1080 262" role="img" aria-labelledby="title desc">',
        '<title id="title">Hưng’s code garden</title>',
        f'<desc id="desc">{desc}</desc>', DEFS,
        '<g clip-path="url(#frame)">', landscape(),
        '<path fill="#ade865" d="M50 47V35H37v-4h-5V20h12v4h6v8h3V22h5v-5h15v10h-4v5h-6v4h-8v11Z"/>',
        '<text x="88" y="47" fill="#f5ffdc" font-weight="bold" font-size="34">Code garden</text>',
        f'<text x="540" y="46" fill="#b4e5cb" font-size="24" text-anchor="middle">{interval}</text>',
        f'<text x="1045" y="46" fill="#cefa81" font-size="27" font-weight="bold" text-anchor="end">{total:,} contributions</text>',
    ]
    for i, count in enumerate(totals):
        parts.append(f'<g transform="translate({67 + 86 * i} 196)">')
        parts.append(plant(i, count, max(totals)))
        parts.append(f'<text y="50" fill="#edffce" font-size="25" text-anchor="middle">{count}</text></g>')
    return '\n'.join(parts + ['</g></svg>', ''])
