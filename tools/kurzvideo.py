#!/usr/bin/env python3
"""Kurzvideos (9:16) aus Podcastfolgen bauen.

Nutzung:
  python3 tools/kurzvideo.py daten/kurzvideos.json [clip-id ...] [--out ordner] [--vorschau]

Ablauf je Clip:
  1. Folgen-Audio dekodieren, Pausen (silencedetect) und Tonhöhe messen.
  2. Sprecherwechsel Paula/Paul über die Tonhöhe finden und mit den Zeilen
     des Skripts (daten/skripte/folge-NN.txt) abgleichen. Stimmt die Zahl der
     Sprecherwechsel nicht mit dem Skript überein, bricht das Tool ab.
  3. Wörter innerhalb einer Zeile anhand der Sprechpausen und Zeichenlänge
     zeitlich verteilen (Untertitel mit Wort-Hervorhebung).
  4. Bilder mit Pillow zeichnen und mit ffmpeg zu MP4 (H.264/AAC) zusammensetzen.
     Dazu je Clip eine .srt-Datei für LinkedIn/YouTube.

Benötigt: ffmpeg, Python mit numpy, scipy, pillow.
"""
import json, os, re, subprocess, sys, math, hashlib
import numpy as np
import scipy.io.wavfile as wavfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
BG, CARD, LINE = (12, 10, 22), (24, 19, 46), (48, 40, 90)
INK, MUTE, ACC, ACC2 = (241, 238, 250), (172, 165, 200), (143, 107, 255), (195, 139, 255)
CACHE = os.path.join(ROOT, ".kurzvideo-cache")


def font(name, size):
    for p in (f"/usr/share/fonts/opentype/inter/{name}.otf",
              f"/usr/share/fonts/truetype/dejavu/{'DejaVuSans-Bold' if 'Bold' in name or 'Black' in name else 'DejaVuSans'}.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ---------------------------------------------------------------- Analyse
def analyse(audio):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5(open(audio, "rb").read()).hexdigest()[:12]
    cf = os.path.join(CACHE, key + ".json")
    if os.path.exists(cf):
        return json.load(open(cf))
    wav = os.path.join(CACHE, key + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio, "-ac", "1", "-ar", "16000", wav], check=True)
    sr, x = wavfile.read(wav)
    x = x.astype(np.float32) / 32768
    dur = len(x) / sr
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=noise=-40dB:d=0.15",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", log)]
    hop, win = int(.02 * sr), int(.04 * sr)
    pitch, rms = [], []
    for i in range(0, len(x) - win, hop):
        f = x[i:i + win] - x[i:i + win].mean()
        e = float(np.sqrt((f * f).mean()))
        rms.append(e)
        if e < 0.01:
            pitch.append(0); continue
        ac = np.correlate(f, f, "full")[win - 1:]
        ac /= ac[0] + 1e-9
        lo, hi = int(sr / 400), int(sr / 70)
        k = lo + int(np.argmax(ac[lo:hi]))
        pitch.append(sr / k if ac[k] > 0.45 else 0)
    os.remove(wav)
    data = {"dur": dur, "sil": list(zip(st, en)), "pitch": pitch, "rms": rms}
    json.dump(data, open(cf, "w"))
    return data


def turns_from(data):
    p = np.array(data["pitch"])
    segs, t = [], 0.0
    for a, b in data["sil"]:
        if a > t + 0.05:
            segs.append([t, a])
        t = b
    if data["dur"] > t + 0.05:
        segs.append([t, data["dur"]])
    turns = []
    for a, b in segs:
        q = p[int(a / .02):int(b / .02)]
        q = q[q > 0]
        lab = "PAULA" if len(q) and np.median(q) > 145 else "PAUL"
        if turns and turns[-1]["who"] == lab:
            turns[-1]["end"] = b; turns[-1]["segs"].append([a, b])
        else:
            turns.append({"who": lab, "start": a, "end": b, "segs": [[a, b]]})
    return turns


def words_for_turn(turn, text):
    """Wörter einer Zeile auf die Sprechabschnitte der Zeile verteilen."""
    words = text.split()
    segs = turn["segs"]
    wl = [len(w) + 1.5 for w in words]
    total = sum(wl)
    # Pausen bevorzugt an Satzzeichen: jede Pause dem Wortende mit Satzzeichen zuordnen,
    # dessen geschätzter Zeitpunkt am nächsten liegt.
    speech = sum(b - a for a, b in segs)
    cum = np.cumsum(wl) / total * speech  # geschätzte Sprechzeit am Wortende
    seg_cum = np.cumsum([b - a for a, b in segs])
    anchors = []  # (wortindex, segmentindex) Wort endet am Ende von Segment
    last_w = -1
    for si in range(len(segs) - 1):
        target = seg_cum[si]
        cand = [i for i, w in enumerate(words[:-1]) if i > last_w and re.search(r"[.,:;?!]$", w)]
        if not cand:
            cand = [i for i in range(last_w + 1, len(words) - 1)]
        if not cand:
            break
        i = min(cand, key=lambda i: abs(cum[i] - target))
        if abs(cum[i] - target) > 2.5:  # keine plausible Stelle: Pause ignorieren
            continue
        anchors.append((i, si)); last_w = i
    # Abschnitte zwischen Ankern bilden
    out = []
    w0, s0 = 0, 0
    for wi, si in anchors + [(len(words) - 1, len(segs) - 1)]:
        ws = words[w0:wi + 1]
        if not ws:
            continue
        sub = segs[s0:si + 1]
        t_list = []
        for a, b in sub:
            t_list.append((a, b))
        span = sum(b - a for a, b in t_list)
        lens = [len(w) + 1.5 for w in ws]
        tot = sum(lens)
        acc = 0.0

        def at(x):  # Sprechzeit -> Echtzeit
            for a, b in t_list:
                if x <= b - a:
                    return a + x
                x -= b - a
            return t_list[-1][1]
        for w, l in zip(ws, lens):
            s = at(acc / tot * span); acc += l
            e = at(acc / tot * span)
            out.append({"w": w, "s": s, "e": e})
        w0, s0 = wi + 1, si + 1
    return out


def timeline(folge_nr, audio):
    skript = os.path.join(ROOT, "daten", "skripte", f"folge-{folge_nr:02d}.txt")
    lines = [l for l in open(skript, encoding="utf-8").read().splitlines() if l.strip()]
    data = analyse(audio)
    turns = turns_from(data)
    who = [l.split(":", 1)[0].strip().upper() for l in lines]
    if len(turns) != len(lines) or [t["who"] for t in turns] != who:
        sys.exit(f"Sprecherwechsel passen nicht zum Skript: {len(turns)} Abschnitte im Audio, {len(lines)} Zeilen im Skript.")
    out = []
    for n, (t, l) in enumerate(zip(turns, lines), 1):
        text = l.split(":", 1)[1].strip()
        out.append({"zeile": n, "who": t["who"], "start": t["start"], "end": t["end"],
                    "text": text, "words": words_for_turn(t, text)})
    return out, data


# ---------------------------------------------------------------- Zeichnen
def wrap(draw, text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def background(clip, folge):
    im = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse((-300, 200, 700, 1200), fill=(52, 30, 120))
    g.ellipse((500, 900, 1500, 1900), fill=(70, 30, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    im = Image.blend(im, glow, 0.85)
    d = ImageDraw.Draw(im)
    cover = Image.open(os.path.join(ROOT, "img", "cover.png")).convert("RGB").resize((190, 190), Image.LANCZOS)
    mask = Image.new("L", (190, 190), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 189, 189), 28, fill=255)
    im.paste(cover, (90, 150), mask)
    d.text((310, 168), "VERSICHERUNGS NEWS", font=font("InterDisplay-Bold", 40), fill=INK)
    d.text((310, 214), "KOMPAKT", font=font("InterDisplay-Black", 64), fill=ACC2)
    d.text((310, 296), f"Folge {folge['nr']} · {folge['titel']}", font=font("Inter-Medium", 30), fill=MUTE)
    # Hook
    size = 74
    while True:
        fh = font("InterDisplay-ExtraBold", size)
        hook_lines = wrap(d, clip["hook"], fh, W - 180)
        if len(hook_lines) <= 3 or size <= 50:
            break
        size -= 6
    y = 440
    for ln in hook_lines[:4]:
        d.text((90, y), ln, font=fh, fill=INK); y += int(size * 1.19)
    if clip.get("unterzeile"):
        d.text((90, y + 14), clip["unterzeile"], font=font("Inter-SemiBold", 36), fill=ACC2)
    # Fußzeile (oberhalb der App-Bedienelemente)
    d.text((90, 1560), "Ganze Folge auf Spotify", font=font("Inter-SemiBold", 34), fill=INK)
    d.text((90, 1606), "versicherungs-news-kompakt.de", font=font("Inter-Medium", 32), fill=MUTE)
    return im


def chunks(words, maxc=34):
    """Sätze bilden und jeden Satz in gleichmäßige Stücke von höchstens ~maxc Zeichen teilen."""
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.?!:]$", w["w"]):
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)
    out = []
    for snt in sents:
        total = len(" ".join(x["w"] for x in snt))
        n = max(1, math.ceil(total / maxc))
        target = total / n
        part, acc = [], 0
        for w in snt:
            if part and acc + len(w["w"]) / 2 > target:
                out.append(part); part, acc = [], 0
            part.append(w); acc += len(w["w"]) + 1
        if part:
            out.append(part)
    return out


def render(clip, folge, tl, data, outdir, vorschau=False):
    a, b = clip["von"], clip["bis"]
    sel = [z for z in tl if a <= z["zeile"] <= b]
    t0 = sel[0]["start"] - 0.15
    t1 = sel[-1]["end"] + 0.6
    dur = t1 - t0
    words = [dict(w, who=z["who"]) for z in sel for w in z["words"]]
    caps = []
    for z in sel:
        for c in chunks([dict(w, who=z["who"]) for w in z["words"]]):
            caps.append(c)
    bg = background(clip, folge)
    fcap_big = font("InterDisplay-ExtraBold", 66)
    fwho = font("Inter-Bold", 34)
    rms = np.array(data["rms"])
    os.makedirs(outdir, exist_ok=True)
    base = os.path.join(outdir, clip["id"])
    if vorschau:
        frames = [int((dur * f) * FPS) for f in (0.15, 0.5, 0.85)]
    else:
        frames = range(int(dur * FPS))
        proc = subprocess.Popen([
            "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
            "-i", "-", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", folge["audio_pfad"],
            "-af", f"afade=t=in:d=0.15,afade=t=out:st={dur - 0.5:.3f}:d=0.5",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", base + ".mp4"],
            stdin=subprocess.PIPE)
    nbars = 36
    for fi in frames:
        t = t0 + fi / FPS
        im = bg.copy()
        d = ImageDraw.Draw(im)
        cur = next((z for z in sel if z["start"] - 0.3 <= t <= z["end"] + 0.3), sel[0])
        # Sprecher-Badge
        who = "Paula" if cur["who"] == "PAULA" else "Paul"
        bw = d.textlength(who.upper(), font=fwho) + 60
        d.rounded_rectangle((90, 860, 90 + bw, 920), 30, fill=ACC if who == "Paul" else ACC2)
        d.text((120, 869), who.upper(), font=fwho, fill=BG)
        # Balken (Lautstärke der letzten Momente)
        i = int(t / .02)
        for k in range(nbars):
            j = i - (nbars - 1 - k) * 2
            v = rms[j] if 0 <= j < len(rms) else 0
            h = max(8, min(220, v * 1400))
            x = 90 + k * 25
            col = ACC if k % 2 else ACC2
            d.rounded_rectangle((x, 1050 - h / 2, x + 14, 1050 + h / 2), 7, fill=col)
        # Untertitel
        c = next((c for c in caps if c[0]["s"] - 0.05 <= t <= c[-1]["e"] + 0.25), None)
        if c is None:
            c = min(caps, key=lambda c: min(abs(c[0]["s"] - t), abs(c[-1]["e"] - t)))
            if not (c[-1]["e"] < t < c[-1]["e"] + 0.6):
                c = None
        if c:
            fcap = fcap_big
            longest = max(d.textlength(w["w"], font=fcap) for w in c)
            if longest > W - 180:
                fcap = font("InterDisplay-ExtraBold", int(66 * (W - 180) / longest))
            lines, line = [], []
            for w in c:
                test = " ".join(x["w"] for x in line + [w])
                if line and d.textlength(test, font=fcap) > W - 180:
                    lines.append(line); line = []
                line.append(w)
            lines.append(line)
            y = 1230 - (len(lines) - 1) * 42
            for ln in lines:
                x = 90
                for w in ln:
                    active = w["s"] <= t <= w["e"] + 0.05
                    spoken = t > w["e"]
                    col = ACC2 if active else (INK if spoken else (150, 143, 180))
                    d.text((x, y), w["w"], font=fcap, fill=col)
                    x += d.textlength(w["w"] + " ", font=fcap)
                y += 84
        # Fortschritt
        d.rounded_rectangle((90, 1500, W - 90, 1508), 4, fill=LINE)
        d.rounded_rectangle((90, 1500, 90 + (W - 180) * min(1, (t - t0) / dur), 1508), 4, fill=ACC)
        if vorschau:
            im.save(f"{base}-vorschau-{fi}.png")
        else:
            proc.stdin.write(im.tobytes())
    if not vorschau:
        proc.stdin.close(); proc.wait()
        # SRT
        def ts(x):
            x = max(0, x); h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
            return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")
        with open(base + ".srt", "w", encoding="utf-8") as f:
            for n, c in enumerate(caps, 1):
                f.write(f"{n}\n{ts(c[0]['s'] - t0)} --> {ts(c[-1]['e'] - t0 + 0.2)}\n{' '.join(w['w'] for w in c)}\n\n")
    return dur


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(ROOT, "kurzvideos")
    if "--out" in sys.argv:
        args.remove(out)
    vorschau = "--vorschau" in sys.argv
    cfg = json.load(open(args[0], encoding="utf-8"))
    want = set(args[1:])
    folgen = {f["nr"]: f for f in json.load(open(os.path.join(ROOT, "daten", "folgen.json"), encoding="utf-8"))["folgen"]}
    tls = {}
    for clip in cfg["clips"]:
        if want and clip["id"] not in want:
            continue
        f = dict(folgen[clip["folge"]])
        f["audio_pfad"] = os.path.join(ROOT, f["audio"])
        if clip["folge"] not in tls:
            tls[clip["folge"]] = timeline(clip["folge"], f["audio_pfad"])
        tl, data = tls[clip["folge"]]
        d = render(clip, f, tl, data, out, vorschau)
        print(f"{clip['id']}: {d:.1f} s")


if __name__ == "__main__":
    main()
