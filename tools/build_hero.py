"""Draws docs/images/hero.svg: the phase diagram of the Ramsey model, with the paths that lead nowhere and the one that leads to the steady state."""

from pathlib import Path

import pymacro103 as pm
from pymacro103._flow import follow

W, H = 1488, 800
LEFT, HIGH, TOP = 640, 52.0, 5.3  # the diagram begins behind the words
m = pm.ramsey()
arms, f = m._flow_arms(), m._flow_arms().f


def at(k: float, c: float) -> tuple[float, float]:
    return LEFT + 40 + (W - LEFT - 90) * k / HIGH, H - 70 - (H - 130) * c / TOP


def line(points: list, color: str, width: float, more: str = "") -> str:
    inside = [at(k, c) for k, c in points if 0 <= k <= HIGH and 0 <= c <= TOP]
    return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in inside)}" stroke="{color}" stroke-width="{width}" {more}/>' if len(inside) > 1 else ""


grid = [HIGH * i / 120 for i in range(1, 121)]
others = [follow(f, k, arms.at(k) * part, 160, most=HIGH) for k in (3, 7, 12) for part in (0.4, 0.65, 0.85, 0.96, 1.05, 1.18, 1.4, 1.8)]
others += [follow(f, k, arms.at(k) * part, 160, most=HIGH) for k in (36, 44, 50) for part in (0.6, 0.8, 0.93, 1.06, 1.2)]
kx, ky = at(m["k*"], m["c*"])
x0, y0 = at(0, 0)
parts = [
    '<defs><radialGradient id="g" cx="68%" cy="46%" r="60%"><stop offset="0" stop-color="#1b3a6b"/><stop offset="1" stop-color="#0a1628"/></radialGradient>'
    '<filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter></defs>',
    f'<rect width="{W}" height="{H}" fill="url(#g)"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">',
    f'<path d="M{x0:.0f} 50 V{y0:.0f} H{W - 40}" stroke="#64809f" stroke-width="3"/>',
    *(line(p, "#7dd3fc", 1.6, 'opacity="0.38"') for p in others),
    line([(k, m["A"] * k ** (1 / 3) - 0.01 * k) for k in grid], "#38bdf8", 5),
    f'<path d="M{kx:.1f} {y0:.0f} V60" stroke="#f1f5f9" stroke-width="4"/>',
    line([(k, arms.at(k)) for k in grid], "#f5b453", 16, 'opacity="0.55" filter="url(#b)"'),
    line([(k, arms.at(k)) for k in grid], "#f5b453", 7),
    f'</g><circle cx="{kx:.1f}" cy="{ky:.1f}" r="15" fill="#ffffff" stroke="#0a1628" stroke-width="5"/>',
]
size = f'viewBox="0 0 {W} {H}" width="{W}" height="{H}"'
(Path(__file__).resolve().parents[1] / "docs" / "images" / "hero.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" {size}>' + "\n".join(p for p in parts if p) + "</svg>\n", encoding="utf-8")
