"""Flat vector silhouettes drawn with matplotlib patches (no external artwork)."""
import numpy as np
from matplotlib.patches import Polygon, Rectangle, Circle, FancyBboxPatch, PathPatch
from matplotlib.path import Path

def drop(ax, x, y, s, color="#2E86C1", z=5):
    """Water drop centred at (x, y), total height s."""
    r = s * 0.3; cy = y - s / 2 + r; tip = y + s / 2
    d = tip - cy; th = np.arcsin(r / d)
    a0 = np.pi / 2 - (np.pi / 2 - th)
    angles = np.linspace(np.pi / 2 + (np.pi / 2 - th), np.pi / 2 - (np.pi / 2 - th) + 2 * np.pi, 80)
    v = [(x, tip)] + [(x + r * np.cos(t), cy + r * np.sin(t)) for t in angles]
    ax.add_patch(Polygon(v, closed=True, fc=color, ec="none", zorder=z))
    ax.add_patch(Circle((x - r * 0.35, cy + r * 0.1), r * 0.22, fc="white", ec="none", alpha=0.55, zorder=z + 1))

def wafer(ax, x, y, s, color="#5D6D7E", z=5):
    ax.add_patch(Circle((x, y), s / 2, fc=color, ec="none", zorder=z))
    n = 5; d = s / (n + 1.4)
    for i in range(n):
        for j in range(n):
            cx = x - (n - 1) / 2 * d + i * d; cy = y - (n - 1) / 2 * d + j * d
            if (cx - x) ** 2 + (cy - y) ** 2 < (s / 2 - d * 0.6) ** 2:
                ax.add_patch(Rectangle((cx - d * 0.38, cy - d * 0.38), d * 0.76, d * 0.76, fc="white", ec="none", alpha=0.55, zorder=z + 1))
    ax.add_patch(Rectangle((x - s * 0.08, y - s / 2 - s * 0.01), s * 0.16, s * 0.05, fc="white", ec="none", zorder=z + 1))

def fab(ax, x, y, s, color="#34495E", z=5):
    """Factory with two stacks; (x, y) is bottom-centre."""
    w = s; h = s * 0.45
    pts = [(x - w / 2, y), (x - w / 2, y + h), (x - w / 6, y + h + s * 0.18), (x - w / 6, y + h), (x + w / 6, y + h + s * 0.18), (x + w / 6, y + h), (x + w / 2, y + h + s * 0.18), (x + w / 2, y)]
    ax.add_patch(Polygon(pts, closed=True, fc=color, ec="none", zorder=z))
    ax.add_patch(Rectangle((x - w * 0.42, y), w * 0.1, h + s * 0.45, fc=color, ec="none", zorder=z))
    for k in range(3):
        ax.add_patch(Rectangle((x - w * 0.25 + k * w * 0.2, y + h * 0.35), w * 0.1, h * 0.25, fc="white", ec="none", alpha=0.7, zorder=z + 1))

def chip(ax, x, y, s, color="#1B2631", hbm=True, z=5):
    """Accelerator package: GPU die with HBM stacks on an interposer."""
    ax.add_patch(FancyBboxPatch((x - s / 2, y - s * 0.32), s, s * 0.64, boxstyle="round,pad=0,rounding_size=%g" % (s * 0.04), fc="#AAB7B8", ec="none", zorder=z))
    ax.add_patch(Rectangle((x - s * 0.17, y - s * 0.2), s * 0.34, s * 0.4, fc=color, ec="none", zorder=z + 1))
    if hbm:
        for sx in (-1, 1):
            for k in range(3):
                ax.add_patch(Rectangle((x + sx * s * 0.25 - s * 0.07, y - s * 0.22 + k * s * 0.155), s * 0.14, s * 0.12, fc="#C0392B", ec="none", zorder=z + 1))
    for k in range(7):
        for yy in (y - s * 0.32 - s * 0.05, y + s * 0.32):
            ax.add_patch(Rectangle((x - s * 0.42 + k * s * 0.135, yy), s * 0.05, s * 0.05, fc="#7F8C8D", ec="none", zorder=z))

def datacentre(ax, x, y, s, color="#1F618D", z=5):
    """Three server racks; (x, y) bottom-centre."""
    w = s * 0.28
    for k in (-1, 0, 1):
        x0 = x + k * w * 1.15 - w / 2
        ax.add_patch(Rectangle((x0, y), w, s * 0.8, fc=color, ec="none", zorder=z))
        for r in range(6):
            ax.add_patch(Rectangle((x0 + w * 0.12, y + s * 0.07 + r * s * 0.12), w * 0.76, s * 0.05, fc="white", ec="none", alpha=0.6, zorder=z + 1))

def cooling_tower(ax, x, y, s, color="#7F8C8D", z=5):
    """Hyperbolic cooling tower with vapour; (x, y) bottom-centre."""
    t = np.linspace(0, 1, 30); half = s * (0.34 - 0.10 * t - 0.12 * np.sin(np.pi * t))
    left = [(x - half[i], y + t[i] * s * 0.75) for i in range(len(t))]; right = [(x + half[i], y + t[i] * s * 0.75) for i in range(len(t))][::-1]
    ax.add_patch(Polygon(left + right, closed=True, fc=color, ec="none", zorder=z))
    for k, (dx, r) in enumerate(((0, 0.12), (0.1, 0.1), (-0.08, 0.09))):
        ax.add_patch(Circle((x + dx * s, y + s * (0.86 + 0.08 * k)), r * s, fc="#D6EAF8", ec="none", zorder=z - 1))

def bolt(ax, x, y, s, color="#F1C40F", z=5):
    pts = [(x + 0.1 * s, y + 0.5 * s), (x - 0.25 * s, y - 0.05 * s), (x - 0.02 * s, y - 0.05 * s), (x - 0.12 * s, y - 0.5 * s), (x + 0.25 * s, y + 0.08 * s), (x + 0.02 * s, y + 0.08 * s)]
    ax.add_patch(Polygon(pts, closed=True, fc=color, ec="#B7950B", lw=0.4, zorder=z))

def pylon(ax, x, y, s, color="#566573", z=5):
    """Transmission tower; (x, y) bottom-centre."""
    lw = 1.6
    ax.plot([x - s * 0.25, x, x + s * 0.25], [y, y + s, y], color=color, lw=lw, zorder=z, solid_capstyle="round")
    for f in (0.55, 0.8):
        ax.plot([x - s * 0.3, x + s * 0.3], [y + s * f, y + s * f], color=color, lw=lw, zorder=z)
    ax.plot([x - s * 0.17, x + s * 0.12], [y + s * 0.3, y + s * 0.55], color=color, lw=lw * 0.6, zorder=z)
    ax.plot([x + s * 0.17, x - s * 0.12], [y + s * 0.3, y + s * 0.55], color=color, lw=lw * 0.6, zorder=z)
