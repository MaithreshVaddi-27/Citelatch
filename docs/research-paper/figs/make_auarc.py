"""Generate figs/auarc.html (diagram-design line chart) from measured AUARC data."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent.parent
data = json.loads((ROOT / "experiments/results/gate3-lite/auarc.json").read_text())
series = [
    ("gate3_mlx_llama32_3b", "MLX 3B", "#2456a6", 3.2, "", True),
    ("gate3_llamacpp_lfm25_1p2b", "llama.cpp 1.2B", "#7c8f6f", 2.2, "", False),
    ("gate3_gemma3_1b", "gemma3:1b hist.", "#5e7a9b", 2.2, 'stroke-dasharray="7,4"', False),
]
L, T, R, B = 110, 56, 1170, 512


def X(c):
    return L + c * (R - L)


def Y(a):
    return B - a * (B - T)


def pts(key):
    return " ".join(f"{X(p['coverage']):.1f},{Y(p['selective_accuracy']):.1f}" for p in data[key]["curve"])


svg = [f'<rect x="{L}" y="{T}" width="{R-L}" height="{B-T}" fill="#ffffff" stroke="#c3cad4" stroke-width="1"/>']
for gy in (0.25, 0.5, 0.75, 1.0):
    y = Y(gy)
    svg.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="#1b2739" stroke-opacity="0.08" stroke-width="1"/>')
    svg.append(f'<text x="{L-14}" y="{y+6}" font-size="19" font-family="\'IBM Plex Mono\',monospace" fill="#45566e" text-anchor="end">{gy:.2f}</text>')
svg.append(f'<text x="{L-14}" y="{Y(0)+6}" font-size="19" font-family="\'IBM Plex Mono\',monospace" fill="#45566e" text-anchor="end">0.00</text>')
for gx, lab in [(0, "0"), (0.25, "0.25"), (0.5, "0.50"), (0.75, "0.75"), (1.0, "1.0")]:
    svg.append(f'<text x="{X(gx)}" y="{B+32}" font-size="19" font-family="\'IBM Plex Mono\',monospace" fill="#45566e" text-anchor="middle">{lab}</text>')
for key, name, color, w, dash, focal in series:
    svg.append(f'<polyline points="{pts(key)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" {dash}/>')
    if focal:
        for i, p in enumerate(data[key]["curve"]):
            if i % 3 == 0 or i == len(data[key]["curve"]) - 1:
                svg.append(f'<circle cx="{X(p["coverage"]):.1f}" cy="{Y(p["selective_accuracy"]):.1f}" r="5" fill="{color}"/>')
for key, color, dy in [("gate3_mlx_llama32_3b", "#2456a6", 34), ("gate3_llamacpp_lfm25_1p2b", "#5f7552", 34), ("gate3_gemma3_1b", "#5e7a9b", 34)]:
    p = data[key]["curve"][-1]
    svg.append(f'<text x="{X(p["coverage"])-12}" y="{Y(p["selective_accuracy"])+dy}" font-size="21" font-weight="600" font-family="\'Source Sans 3\',sans-serif" fill="{color}" text-anchor="end">acc {p["selective_accuracy"]:.2f}</text>')
svg.append(f'<text x="{(L+R)/2}" y="{B+72}" font-size="20" font-family="\'IBM Plex Mono\',monospace" fill="#45566e" text-anchor="middle" letter-spacing="2">COVERAGE (FRACTION ANSWERED)</text>')
svg.append(f'<text x="34" y="{(T+B)/2}" font-size="20" font-family="\'IBM Plex Mono\',monospace" fill="#45566e" text-anchor="middle" letter-spacing="2" transform="rotate(-90 34 {(T+B)/2})">SELECTIVE ACCURACY</text>')
svg.append('<line x1="32" y1="606" x2="1208" y2="606" stroke="#c3cad4" stroke-width="1"/>')
lx = 110
for key, name, color, w, dash, focal in series:
    risk = data[key]["auarc_risk"]
    label = f"{name} - risk {risk:.3f}"
    svg.append(f'<line x1="{lx}" y1="632" x2="{lx+44}" y2="632" stroke="{color}" stroke-width="{w}" {dash}/><text x="{lx+56}" y="639" font-size="20" font-family="\'Source Sans 3\',sans-serif" fill="#1b2739">{label}</text>')
    lx += 56 + len(label) * 10 + 70
body = "\n".join(svg)
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>TrustRAG AUARC</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital@0;1&family=Source+Sans+3:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  :root {{ --color-paper:#ffffff; --color-ink:#1b2739; --color-muted:#45566e; --font-sans:'Source Sans 3',system-ui,sans-serif; --font-serif:'Source Serif 4',Georgia,serif; --font-mono:'IBM Plex Mono',ui-monospace,monospace; }}
  body {{ font-family: var(--font-sans); background:#ffffff; color:var(--color-ink); min-height:100vh; display:flex; align-items:center; justify-content:center; padding:3rem 2rem; }}
  .frame {{ max-width:1240px; width:100%; }}
  .diagram-container {{ width:100%; overflow-x:auto; }}
  .eyebrow {{ font-family:var(--font-mono); font-size:0.66rem; font-weight:500; letter-spacing:0.18em; text-transform:uppercase; color:var(--color-muted); margin-bottom:0.5rem; }}
  h1 {{ font-family:var(--font-serif); font-size:clamp(1.5rem,2.4vw+0.75rem,2rem); font-weight:400; letter-spacing:-0.02em; line-height:1.15; margin-bottom:1.5rem; }}
  svg {{ width:100%; min-width:1240px; display:block; background:#ffffff; }}
  @media print {{ .diagram-container{{overflow-x:visible}} svg{{min-width:0}} }}
</style>
</head>
<body>
<div class="frame">
  <p class="eyebrow">Line chart · Selective risk</p>
  <h1>AUARC risk-coverage by leg</h1>
  <div class="diagram-container">
  <svg viewBox="0 0 1240 660" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="trustrag-auarc-title trustrag-auarc-desc">
    <title id="trustrag-auarc-title">AUARC risk-coverage by leg</title>
    <desc id="trustrag-auarc-desc">Selective accuracy versus coverage for three fixture-pilot legs; the MLX Llama-3.2-3B leg sustains the highest selective accuracy at every coverage.</desc>
{body}
  </svg>
  </div>
</div>
</body>
</html>
"""
out = pathlib.Path(__file__).with_name("auarc.html")
out.write_text(html)
print("wrote", out)
