#!/usr/bin/env python3
"""AstraSignal: generates the app icons for iOS and Android from one description.

8 glyphs x 3 palettes = 24 icons. The first one (star4-mono, minimal black and white) is the
default app icon; the others can be chosen in Settings > AstraSignal > App icon.

Writes (and overwrites) only generated files, plus the blocks between the
"AstraSignal icons: generated" markers in AppIcon.swift, AppIconPreset.kt and AndroidManifest.xml.
Run again after changing GLYPHS or PALETTES:  python3 -I scripts/generate-icons.py
"""
import json
import math
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IOS = os.path.join(ROOT, "ios")
AND = os.path.join(ROOT, "android")

C = 512.0  # centre of the 1024 canvas


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def star4(cx, cy, R, k=0.18, rot=0.0):
    """Four-pointed sparkle star: tips at R, concave sides pulled to k*R towards the centre."""
    pts = []
    for i in range(4):
        a = rot + i * math.pi / 2 - math.pi / 2
        pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    d = "M%s %s" % (f(pts[0][0]), f(pts[0][1]))
    for i in range(4):
        a = rot + i * math.pi / 2 - math.pi / 2 + math.pi / 4
        ctrl = (cx + k * R * math.cos(a), cy + k * R * math.sin(a))
        p = pts[(i + 1) % 4]
        d += "Q%s %s %s %s" % (f(ctrl[0]), f(ctrl[1]), f(p[0]), f(p[1]))
    return d + "Z"


def circle(cx, cy, r, ccw=False):
    s = 0 if ccw else 1
    return "M%s %sA%s %s 0 1 %d %s %sA%s %s 0 1 %d %s %sZ" % (
        f(cx - r), f(cy), f(r), f(r), s, f(cx + r), f(cy), f(r), f(r), s, f(cx - r), f(cy))


def bar(x1, y1, x2, y2, w):
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy)
    ox, oy = -dy / n * w / 2, dx / n * w / 2
    return "M%s %sL%s %sL%s %sL%s %sZ" % (
        f(x1 + ox), f(y1 + oy), f(x2 + ox), f(y2 + oy), f(x2 - ox), f(y2 - oy), f(x1 - ox), f(y1 - oy))


def g_star4():
    return star4(C, C, 330)


def g_star8():
    return star4(C, C, 340, 0.16) + star4(C, C, 250, 0.4, math.pi / 4)


def g_sparkle():
    return star4(470, 560, 290) + star4(730, 290, 110) + star4(300, 260, 60)


def g_bubble():
    # speech bubble (circle + tail) with a star cut out of it (even-odd)
    r = 300
    tail = "M%s %sL%s %sL%s %sZ" % (f(C - 250), f(C + 160), f(C - 300), f(C + 330), f(C - 110), f(C + 270))
    return circle(C, C - 10, r) + tail + star4(C, C - 10, 190, 0.2)


def g_orbit():
    # ring with a star in the middle
    return circle(C, C, 330) + circle(C, C, 280, ccw=True) + star4(C, C, 200, 0.2) + circle(C + 233, C - 233, 42)


def g_crescent():
    # crescent: outer arc of a circle, inner arc of a shifted circle
    R, r, dx = 320, 270, 140
    cx, cy = C - 40, C
    # intersection points of the two circles
    x = (R * R - r * r + dx * dx) / (2 * dx)
    y = math.sqrt(R * R - x * x)
    p1 = (cx + x, cy - y)
    p2 = (cx + x, cy + y)
    d = "M%s %sA%s %s 0 1 0 %s %sA%s %s 0 0 1 %s %sZ" % (
        f(p1[0]), f(p1[1]), f(R), f(R), f(p2[0]), f(p2[1]), f(r), f(r), f(p1[0]), f(p1[1]))
    return d + star4(C + 210, C - 70, 120, 0.2)


def g_ghost():
    # dome, straight sides, three scallops at the bottom, two eyes (even-odd)
    left, right, top, bottom = C - 260, C + 260, C - 330, C + 300
    rr = (right - left) / 2
    d = "M%s %s" % (f(left), f(top + rr))
    d += "A%s %s 0 0 1 %s %s" % (f(rr), f(rr), f(right), f(top + rr))
    d += "L%s %s" % (f(right), f(bottom))
    w = (right - left) / 3
    for i in range(3):
        x0 = right - i * w
        d += "Q%s %s %s %s" % (f(x0 - w / 4), f(bottom - 80), f(x0 - w / 2), f(bottom))
        d += "Q%s %s %s %s" % (f(x0 - 3 * w / 4), f(bottom + 80), f(x0 - w), f(bottom))
    d += "L%s %sZ" % (f(left), f(top + rr))
    eyes = circle(C - 95, C - 60, 48, ccw=True) + circle(C + 95, C - 60, 48, ccw=True)
    return d + eyes


def g_constellation():
    pts = [(250, 700), (420, 450), (640, 560), (780, 300)]
    d = ""
    for a, b in zip(pts, pts[1:]):
        d += bar(a[0], a[1], b[0], b[1], 26)
    for (x, y) in pts[:-1]:
        d += circle(x, y, 52)
    return d + star4(pts[-1][0], pts[-1][1], 140, 0.2)


GLYPHS = [
    ("star4", "Star", g_star4, False),
    ("star8", "Polaris", g_star8, False),
    ("sparkle", "Sparkle", g_sparkle, False),
    ("bubble", "Star bubble", g_bubble, True),
    ("orbit", "Orbit", g_orbit, True),
    ("crescent", "Crescent", g_crescent, False),
    ("ghost", "Ghost", g_ghost, True),
    ("constellation", "Constellation", g_constellation, False),
]

# (id, label, background top, background bottom, glyph colour)
MONO = ("mono", "Black", "#000000", "#141414", "#FFFFFF")
INVERSE = ("light", "White", "#FFFFFF", "#ECECEC", "#000000")
COLORS = {
    "star4": ("midnight", "Midnight", "#2A2F7A", "#05061A", "#EDEDFF"),
    "star8": ("gold", "Gold", "#1C1C1C", "#000000", "#D9B44A"),
    "sparkle": ("rose", "Rose", "#FF6A88", "#7B2FD0", "#FFFFFF"),
    "bubble": ("ocean", "Ocean", "#2193B0", "#0B3866", "#FFFFFF"),
    "orbit": ("aurora", "Aurora", "#00C9A7", "#3A1C71", "#FFFFFF"),
    "crescent": ("ember", "Ember", "#FF8A00", "#C8235F", "#FFFFFF"),
    "ghost": ("lavender", "Lavender", "#E0C3FC", "#8EC5FC", "#1A1A2E"),
    "constellation": ("forest", "Forest", "#2F7336", "#0B2E13", "#E9FFE9"),
}

ICONS = []
for gid, glabel, fn, evenodd in GLYPHS:
    for pid, plabel, top, bottom, fg in (MONO, INVERSE, COLORS[gid]):
        ICONS.append(dict(id="%s-%s" % (gid, pid), label="%s · %s" % (glabel, plabel), path=fn(), evenodd=evenodd,
                          top=top, bottom=bottom, fg=fg))
DEFAULT = ICONS[0]  # star4-mono


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def srgb(h):
    r, g, b = rgb(h)
    return "srgb:%.5f,%.5f,%.5f,1.00000" % (r, g, b)


def camel(s):
    parts = re.split(r"[-_]", s)
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])


def snake(s):
    return s.replace("-", "_")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def replace_block(path, start, end, body):
    with open(path, encoding="utf-8") as fh:
        s = fh.read()
    i, j = s.index(start), s.index(end)
    s = s[:i + len(start)] + "\n" + body + s[j:]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(s)


# ---------- iOS ----------

def ios_icon_json(icon):
    return json.dumps({
        "color-space-for-untagged-svg-colors": "display-p3",  # actool fails on "srgb" here
        "fill": {"linear-gradient": [srgb(icon["top"]), srgb(icon["bottom"])]},
        "groups": [{
            "layers": [{
                "fill-specializations": [
                    {"value": {"solid": srgb(icon["fg"])}},
                    {"appearance": "tinted", "value": {"linear-gradient": ["gray:1.00000,1.00000", "gray:0.70000,1.00000"]}},
                ],
                "image-name": "glyph.svg",
                "name": "glyph",
            }],
            "shadow": {"kind": "neutral", "opacity": 0.4},
            "specular": True,
            "translucency": {"enabled": False, "value": 0.5},
        }],
        "supported-platforms": {"squares": ["iOS"]},
    }, indent=2) + "\n"


def svg_glyph(icon):
    rule = ' fill-rule="evenodd"' if icon["evenodd"] else ""
    return ('<svg width="1024" height="1024" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">'
            '<path d="%s" fill="%s"%s/></svg>\n' % (icon["path"], icon["fg"], rule))


def svg_preview(icon):
    rule = ' fill-rule="evenodd"' if icon["evenodd"] else ""
    return ('<svg width="180" height="180" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
            '<rect width="1024" height="1024" rx="230" fill="url(#g)"/>'
            '<path d="%s" fill="%s"%s/></svg>\n' % (icon["top"], icon["bottom"], icon["path"], icon["fg"], rule))


def imageset(path, svg):
    write(os.path.join(path, "preview.svg"), svg)
    write(os.path.join(path, "Contents.json"), json.dumps({
        "images": [{"filename": "preview.svg", "idiom": "universal"}],
        "info": {"author": "xcode", "version": 1},
        "properties": {"preserves-vector-representation": True},
    }, indent=2) + "\n")


def gen_ios():
    icons_dir = os.path.join(IOS, "Signal", "AppIcons")
    previews = os.path.join(IOS, "Signal", "AppIcon.xcassets", "AppIconPreview")
    for name in os.listdir(icons_dir):
        if name.startswith("AstraIcon-"):
            shutil.rmtree(os.path.join(icons_dir, name))
    for name in os.listdir(previews):
        if name.startswith("astra-"):
            shutil.rmtree(os.path.join(previews, name))

    # The primary icon (AppIcon) becomes the AstraSignal default.
    primary = os.path.join(icons_dir, "AppIcon.icon")
    shutil.rmtree(primary)
    write(os.path.join(primary, "icon.json"), ios_icon_json(DEFAULT))
    write(os.path.join(primary, "Assets", "glyph.svg"), svg_glyph(DEFAULT))
    default_preview = os.path.join(previews, "default.imageset")
    shutil.rmtree(default_preview)
    imageset(default_preview, svg_preview(DEFAULT))

    cases, previews_sw, names = [], [], []
    for icon in ICONS[1:]:
        name = "AstraIcon-" + icon["id"]
        names.append(name)
        d = os.path.join(icons_dir, name + ".icon")
        write(os.path.join(d, "icon.json"), ios_icon_json(icon))
        write(os.path.join(d, "Assets", "glyph.svg"), svg_glyph(icon))
        imageset(os.path.join(previews, "astra-" + icon["id"] + ".imageset"), svg_preview(icon))
        case = "astra" + camel(icon["id"])[:1].upper() + camel(icon["id"])[1:]
        cases.append('    case %s = "%s"' % (case, name))
        previews_sw.append("        case .%s: ImageResource.AppIconPreview.astra%s" % (case, camel(icon["id"])[:1].upper() + camel(icon["id"])[1:]))
    swift = os.path.join(IOS, "Signal", "src", "ViewControllers", "AppSettings", "Appearance", "AppIcon.swift")
    replace_block(swift, "    // AstraSignal icons: generated cases", "    // AstraSignal icons: end cases", "\n".join(cases) + "\n")
    replace_block(swift, "        // AstraSignal icons: generated previews", "        // AstraSignal icons: end previews", "\n".join(previews_sw) + "\n")
    all_cases = ",\n".join("        ." + c.split()[1] for c in cases)
    replace_block(swift, "    // AstraSignal icons: generated list", "    // AstraSignal icons: end list",
                  "    static let astraIcons: [AppIcon] = [\n" + all_cases + ",\n    ]\n")

    pbx = os.path.join(IOS, "Signal.xcodeproj", "project.pbxproj")
    with open(pbx, encoding="utf-8") as fh:
        s = fh.read()
    signal_names = "AppIcon-color AppIcon-bubbles AppIcon-white AppIcon-dark AppIcon-dark-variant AppIcon-chat AppIcon-yellow AppIcon-news AppIcon-notes AppIcon-weather AppIcon-wave"
    s = re.sub(r'ASSETCATALOG_COMPILER_ALTERNATE_APPICON_NAMES = "[^"]*";',
               'ASSETCATALOG_COMPILER_ALTERNATE_APPICON_NAMES = "%s %s";' % (signal_names, " ".join(names)), s)
    with open(pbx, "w", encoding="utf-8") as fh:
        fh.write(s)


# ---------- Android ----------

def vd_path(icon, color, scale, offset):
    """VectorDrawable path data: the 1024 canvas scaled into the given viewport box."""
    def tr(m):
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", m.group(0)[1:])]
        cmd = m.group(0)[0]
        if cmd == "A":
            out = []
            for i in range(0, len(nums), 7):
                rx, ry, rot, la, sw, x, y = nums[i:i + 7]
                out += [rx * scale, ry * scale, rot, la, sw, x * scale + offset, y * scale + offset]
            return cmd + " ".join(f(v) if idx % 7 not in (2, 3, 4) else str(int(v)) for idx, v in enumerate(out))
        return cmd + " ".join(f(v * scale + offset) for v in nums)
    data = re.sub(r"[MLQAZ][^MLQAZ]*", lambda m: "Z" if m.group(0)[0] == "Z" else tr(m), icon["path"])
    rule = '\n        android:fillType="evenOdd"' if icon["evenodd"] else ""
    return '    <path\n        android:fillColor="%s"%s\n        android:pathData="%s" />\n' % (color, rule, data)


def gen_android():
    res = os.path.join(AND, "app", "src", "main", "res")
    fres = os.path.join(AND, "feature", "app-settings", "src", "main", "res")
    for folder in (os.path.join(res, "drawable"), os.path.join(res, "mipmap"), os.path.join(res, "mipmap-anydpi-v26"),
                   os.path.join(fres, "drawable")):
        if os.path.isdir(folder):
            for name in os.listdir(folder):
                if name.startswith("astra_icon_"):
                    os.remove(os.path.join(folder, name))

    presets, aliases = [], []
    for i, icon in enumerate(ICONS):
        n = "astra_icon_" + snake(icon["id"])
        # Adaptive icon: 108dp layers, glyph scaled so a 1024 canvas fills 108 (glyph stays in the 66dp safe zone).
        write(os.path.join(res, "drawable", n + "_foreground.xml"),
              '<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by scripts/generate-icons.py -->\n'
              '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n    android:width="108dp"\n    android:height="108dp"\n'
              '    android:viewportWidth="108"\n    android:viewportHeight="108">\n'
              + vd_path(icon, icon["fg"], 108 / 1024.0 * 0.92, 108 * 0.04) + "</vector>\n")
        write(os.path.join(res, "drawable", n + "_background.xml"),
              '<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by scripts/generate-icons.py -->\n'
              '<shape xmlns:android="http://schemas.android.com/apk/res/android">\n'
              '    <gradient\n        android:angle="270"\n        android:endColor="%s"\n        android:startColor="%s" />\n</shape>\n'
              % (icon["bottom"], icon["top"]))
        write(os.path.join(res, "mipmap-anydpi-v26", n + ".xml"),
              '<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by scripts/generate-icons.py -->\n'
              '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
              '    <background android:drawable="@drawable/%s_background" />\n'
              '    <foreground android:drawable="@drawable/%s_foreground" />\n'
              '    <monochrome android:drawable="@drawable/%s_foreground" />\n</adaptive-icon>\n' % (n, n, n))
        # Before Android 8 there are no adaptive icons: a plain layered drawable.
        write(os.path.join(res, "mipmap", n + ".xml"),
              '<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by scripts/generate-icons.py -->\n'
              '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n'
              '    <item android:drawable="@drawable/%s_background" />\n'
              '    <item\n        android:bottom="-12dp"\n        android:drawable="@drawable/%s_foreground"\n'
              '        android:left="-12dp"\n        android:right="-12dp"\n        android:top="-12dp" />\n</layer-list>\n' % (n, n))
        # Preview for the pickers: rounded square + glyph, one vector (Compose can draw gradients in vectors).
        prev = ('<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by scripts/generate-icons.py -->\n'
                '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
                '    xmlns:aapt="http://schemas.android.com/aapt"\n    android:width="64dp"\n    android:height="64dp"\n'
                '    android:viewportWidth="1024"\n    android:viewportHeight="1024">\n'
                '    <path android:pathData="M230 0H794A230 230 0 0 1 1024 230V794A230 230 0 0 1 794 1024H230A230 230 0 0 1 0 794V230A230 230 0 0 1 230 0Z">\n'
                '        <aapt:attr name="android:fillColor">\n'
                '            <gradient\n                android:endColor="%s"\n                android:endX="0"\n                android:endY="1024"\n'
                '                android:startColor="%s"\n                android:startX="0"\n                android:startY="0"\n                android:type="linear" />\n'
                '        </aapt:attr>\n    </path>\n' % (icon["bottom"], icon["top"])
                + vd_path(icon, icon["fg"], 1.0, 0.0) + "</vector>\n")
        write(os.path.join(fres, "drawable", n + "_preview.xml"), prev)

        if i == 0:
            continue
        alias = "RoutingActivityAstra" + "".join(p[:1].upper() + p[1:] for p in icon["id"].split("-"))
        enum = "ASTRA_" + snake(icon["id"]).upper()
        presets.append('  %s(".%s", R.drawable.%s_preview, null),' % (enum, alias, n))
        aliases.append(
            '        <activity-alias\n            android:name=".%s"\n            android:enabled="false"\n            android:exported="true"\n'
            '            android:icon="@mipmap/%s"\n            android:targetActivity=".MainActivity">\n\n'
            '            <intent-filter>\n                <action android:name="android.intent.action.MAIN" />\n\n'
            '                <category android:name="android.intent.category.LAUNCHER" />\n'
            '                <category android:name="android.intent.category.MULTIWINDOW_LAUNCHER" />\n            </intent-filter>\n\n'
            '            <meta-data\n                android:name="android.app.shortcuts"\n                android:resource="@xml/shortcuts" />\n\n'
            '        </activity-alias>\n' % (alias, n))

    kt = os.path.join(AND, "feature", "app-settings", "src", "main", "java", "org", "signal", "appsettings", "appicon", "AppIconPreset.kt")
    replace_block(kt, "  // AstraSignal icons: generated", "  // AstraSignal icons: end", "\n".join(presets) + "\n")
    man = os.path.join(AND, "app", "src", "main", "AndroidManifest.xml")
    replace_block(man, "        <!-- AstraSignal icons: generated -->", "        <!-- AstraSignal icons: end -->", "\n".join(aliases))


if __name__ == "__main__":
    gen_ios()
    gen_android()
    print("%d icons: default %s" % (len(ICONS), DEFAULT["id"]))
