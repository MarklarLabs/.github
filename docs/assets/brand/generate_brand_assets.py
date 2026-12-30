#!/usr/bin/env python3
"""
Marklar Labs Brand Asset Suite Generator (Avatar, Dark/Light Marks & Lockups).

Usage (on NixOS):
    nix-shell -p 'python3.withPackages (ps: [ ps.pillow ps.numpy ])' --run \
        "python3 docs/assets/brand/generate_brand_assets.py --icon /path/to/prepared-icon.jpeg"
"""
from pathlib import Path
import argparse
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

COPY_CONFIG = {
    "owner_prefix": "github.com / MarklarLabs",
    "wordmark_primary": "Marklar",
    "wordmark_suffix": "Labs",
    "top_right_tag": "POST-X86 DARWIN SYSTEMS LAB",
    "lead_line": "Keeping Darwin alive outside the Apple Silicon walled garden.",
    "sub_line": "Frontier experimental lab extending Hackintosh lifespan on abandoned x86 silicon.",
    "columns": [
        ("GALAXITE",      "arm64e Host Stack",        False),
        ("NATIVEMETAL",   "AIR → NIR · AMD & Intel",  False),
        ("GARNET RDNA 4", "RX 9000 · macOS 26",       False),
        ("GARNET APU",    "Radeon 610M · UMA",        True),
    ],
}

# Normalized sub-pixel crystal facet polygons (measured on 2048x2048 DarkChrome-Focus master)
CRYSTAL_POLYGONS_2048 = (
    # Upper-left smoked dark-quartz half
    [(1020.8, 169.2), (1445.1, 412.0), (1241.7, 733.5), (457.7, 1591.4), (265.2, 1479.2), (266.4, 606.9)],
    # Lower-right abyssal obsidian prism half
    [(1780.8, 608.5), (1780.4, 1484.5), (1022.4, 1922.3), (548.3, 1650.1), (1319.1, 801.2)],
    # 1-o'clock blood-ruby Garnet shard
    [(1863.0, 227.5), (1758.8, 516.3), (1425.2, 651.8), (1580.3, 330.1)],
)
SPARK_CENTER_2048 = (1002.0, 1004.0)
SPARK_RADIUS_2048 = 86.0

HERE = Path(__file__).resolve().parent


def _fc_match(pattern: str) -> str | None:
    req_family = pattern.split(":", 1)[0].strip().lower()
    try:
        out = subprocess.check_output(
            ["fc-match", "-f", "%{family}\n%{file}", pattern],
            stderr=subprocess.DEVNULL,
            text=True,
        ).splitlines()
        if len(out) < 2:
            return None
        families = [f.strip().lower() for f in out[0].split(",")]
        path = out[1].strip()
        if req_family and not any(req_family == f for f in families):
            return None
        return path if path and os.path.exists(path) else None
    except (OSError, subprocess.CalledProcessError):
        return None


def load_font(candidates: list[str], fc_patterns: list[str], size: int, weight: int | None = None):
    font_path = None
    for p in candidates:
        if os.path.exists(p):
            font_path = p
            break
    if font_path is None:
        for pat in fc_patterns:
            matched = _fc_match(pat)
            if matched:
                font_path = matched
                break
    if font_path is None:
        raise FileNotFoundError(
            f"Could not locate required sans/mono fonts. Checked: {candidates}"
        )
    font = ImageFont.truetype(font_path, size)
    if weight is not None:
        try:
            axes = font.get_variation_axes()
            has_wght = any(ax.get("name") == b"Weight" or ax.get("tag") == "wght" for ax in axes)
            if has_wght:
                opsz_target = 32 if size >= 56 else 14
                vals = []
                for ax in axes:
                    name = ax.get("name")
                    tag = ax.get("tag")
                    if name == b"Weight" or tag == "wght":
                        vals.append(max(ax["minimum"], min(ax["maximum"], weight)))
                    elif name == b"Optical size" or tag == "opsz":
                        vals.append(max(ax["minimum"], min(ax["maximum"], opsz_target)))
                    else:
                        vals.append(ax["default"])
                font.set_variation_by_axes(vals)
        except (OSError, ValueError, AttributeError):
            pass
    return font


def _inset_polygon(pts: list[tuple[float, float]], inset_px: float) -> list[tuple[float, float]]:
    arr = np.array(pts, dtype=np.float64)
    cx, cy = arr[:, 0].mean(), arr[:, 1].mean()
    out = []
    for x, y in arr:
        dx, dy = x - cx, y - cy
        d = max(1e-6, float(np.hypot(dx, dy)))
        scale = max(0.0, (d - inset_px) / d)
        out.append((cx + dx * scale, cy + dy * scale))
    return out


def extract_transparent_mark(src: Image.Image) -> Image.Image:
    """Return a clean, razor-sharp RGBA standalone mark.
    Preserves existing alpha if present; for opaque square master renders, uses 2x
    supersampled geometric facet polygons plus an unpremultiplied pure-white cleavage
    spark bridge so zero dark halo appears on white GitHub surfaces."""
    rgba = src.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    alpha = arr[:, :, 3]
    if float(alpha.min()) < 240.0 and float((alpha < 16).mean()) > 0.05:
        bbox = rgba.getbbox()
        return rgba.crop(bbox) if bbox else rgba

    h, w, _ = arr.shape
    sx, sy = w / 2048.0, h / 2048.0

    # Render crystal silhouette mask at 2x supersampling for crisp anti-aliased straight bevels.
    ss = 2
    mask_hi = Image.new("L", (w * ss, h * ss), 0)
    mdraw = ImageDraw.Draw(mask_hi)
    for poly in CRYSTAL_POLYGONS_2048:
        scaled = [(x * sx, y * sy) for (x, y) in poly]
        inset = _inset_polygon(scaled, inset_px=0.8 * min(sx, sy))
        mdraw.polygon([(x * ss, y * ss) for (x, y) in inset], fill=255)
    poly_mask = np.array(
        mask_hi.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32
    ) / 255.0

    # Unpremultiplied pure-white optical spark bridge across the diagonal cleavage gap.
    rgb = arr[:, :, :3]
    lum = rgb.max(axis=2)
    yy, xx = np.ogrid[:h, :w]
    scx, scy = SPARK_CENTER_2048[0] * sx, SPARK_CENTER_2048[1] * sy
    srad = SPARK_RADIUS_2048 * 0.5 * (sx + sy)
    rdist = np.sqrt((xx - scx) ** 2 + (yy - scy) ** 2)
    radial_falloff = np.clip(1.0 - rdist / srad, 0.0, 1.0) ** 1.5
    spark_alpha = np.clip((lum - 14.0) / 241.0, 0.0, 1.0) * radial_falloff

    final_alpha = np.maximum(poly_mask, spark_alpha)
    outside = 1.0 - poly_mask
    white_rgb = np.array([248.0, 251.0, 255.0], dtype=np.float32)[None, None, :]
    clean_rgb = rgb * poly_mask[:, :, None] + white_rgb * outside[:, :, None]

    out = np.zeros_like(arr)
    out[:, :, :3] = np.clip(clean_rgb, 0.0, 255.0)
    out[:, :, 3] = np.clip(final_alpha * 255.0, 0.0, 255.0)
    res = Image.fromarray(out.astype(np.uint8), mode="RGBA")
    bbox = res.getbbox()
    return res.crop(bbox) if bbox else res


def build_avatar_1024(mark: Image.Image, out_path: Path) -> None:
    size = 1024
    # Deep abyssal pitch-black backdrop (#050608) preserving dark-chrome contrast while staying < 0.6 MB.
    canvas = Image.new("RGBA", (size, size), (5, 6, 8, 255))
    mw, mh = mark.size
    scale = (size * 0.84) / max(mw, mh)
    tw, th = int(round(mw * scale)), int(round(mh * scale))
    resized = mark.resize((tw, th), Image.Resampling.LANCZOS)
    canvas.alpha_composite(resized, ((size - tw) // 2, (size - th) // 2))
    canvas.convert("RGB").save(out_path, "PNG", optimize=True, compress_level=9)
    sz = out_path.stat().st_size
    if sz >= 1_000_000:
        raise RuntimeError(f"Avatar {out_path} exceeds GitHub 1 MB limit ({sz} bytes)")
    print(f"Generated {out_path} ({sz} bytes)")


def build_mark_512(mark: Image.Image, out_path: Path, light_surface: bool) -> None:
    size = 512
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mw, mh = mark.size
    scale = (size * 0.86) / max(mw, mh)
    tw, th = int(round(mw * scale)), int(round(mh * scale))
    resized = mark.resize((tw, th), Image.Resampling.LANCZOS)
    ox, oy = (size - tw) // 2, (size - th) // 2

    if light_surface:
        alpha_ch = resized.getchannel("A")
        shadow = Image.new("RGBA", (size, size), (15, 18, 24, 0))
        blurred = alpha_ch.filter(ImageFilter.GaussianBlur(radius=9))
        shadow_a = Image.fromarray((np.array(blurred, dtype=np.float32) * 0.20).astype(np.uint8), mode="L")
        shadow.paste((15, 18, 24, 255), (ox, oy + 5), shadow_a)
        canvas = Image.alpha_composite(canvas, shadow)

    canvas.alpha_composite(resized, (ox, oy))
    canvas.save(out_path, "PNG", optimize=True, compress_level=9)
    print(f"Generated {out_path} ({out_path.stat().st_size} bytes)")


def build_lockup(mark_512: Image.Image, out_path: Path, dark_mode: bool) -> None:
    S = 2
    H = 412 * S
    gem = mark_512.crop(mark_512.getbbox())
    gw, gh = gem.size
    target_h = 332 * S
    target_w = int(round(gw * (target_h / gh)))
    gem_rs = gem.resize((target_w, target_h), Image.Resampling.LANCZOS)

    f_primary = load_font(
        ["/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf", "/Library/Fonts/SF-Pro-Display-Semibold.otf"],
        ["Inter:style=SemiBold", "Adwaita Sans:style=SemiBold", "Noto Sans:style=SemiBold", "DejaVu Sans:style=Bold"],
        164 * S,
        weight=600,
    )
    f_suffix = load_font(
        ["/usr/share/fonts/opentype/inter/InterDisplay-Light.otf", "/Library/Fonts/SF-Pro-Display-Light.otf"],
        ["Inter:style=Light", "Adwaita Sans:style=Light", "Noto Sans:style=Light", "DejaVu Sans:style=Book"],
        164 * S,
        weight=320,
    )

    dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
    w1 = dummy.textlength(COPY_CONFIG["wordmark_primary"], font=f_primary)
    w2 = dummy.textlength(COPY_CONFIG["wordmark_suffix"], font=f_suffix)

    pad_left = 36 * S
    gap = 46 * S
    kern_gap = 14 * S
    pad_right = 44 * S
    W = int(round(pad_left + target_w + gap + w1 + kern_gap + w2 + pad_right))

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(gem_rs, (pad_left, (H - target_h) // 2))
    draw = ImageDraw.Draw(canvas)

    tx = pad_left + target_w + gap
    baseline_y = int(round(H * 0.635))
    c_primary = (245, 246, 248, 255) if dark_mode else (20, 22, 26, 255)
    c_suffix = (148, 158, 174, 255) if dark_mode else (106, 114, 126, 255)

    draw.text((tx, baseline_y), COPY_CONFIG["wordmark_primary"], font=f_primary, fill=c_primary, anchor="ls")
    draw.text((tx + w1 + kern_gap, baseline_y), COPY_CONFIG["wordmark_suffix"], font=f_suffix, fill=c_suffix, anchor="ls")

    final = canvas.resize((W // S, H // S), Image.Resampling.LANCZOS)
    final.save(out_path, "PNG", optimize=True, compress_level=9)
    print(f"Generated {out_path} ({final.size[0]}x{final.size[1]}, {out_path.stat().st_size} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Marklar Labs brand asset suite from source icon.")
    parser.add_argument(
        "--icon",
        type=Path,
        required=True,
        help="Path to the prepared Marklar Labs icon image (PNG/JPG/WEBP).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=HERE,
        help="Output directory for generated brand assets (default: docs/assets/brand).",
    )
    args = parser.parse_args()

    if not args.icon.is_file():
        raise FileNotFoundError(f"Source icon not found: {args.icon}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    src = Image.open(args.icon)
    mark = extract_transparent_mark(src)

    dark_mark_path = args.out_dir / "marklar-mark-dark-512.png"
    light_mark_path = args.out_dir / "marklar-mark-light-512.png"
    build_avatar_1024(mark, args.out_dir / "marklar-avatar-1024.png")
    build_mark_512(mark, dark_mark_path, light_surface=False)
    build_mark_512(mark, light_mark_path, light_surface=True)

    dark_512 = Image.open(dark_mark_path).convert("RGBA")
    light_512 = Image.open(light_mark_path).convert("RGBA")
    build_lockup(dark_512, args.out_dir / "marklarlabs-lockup-dark.png", dark_mode=True)
    build_lockup(light_512, args.out_dir / "marklarlabs-lockup-light.png", dark_mode=False)


if __name__ == "__main__":
    main()
