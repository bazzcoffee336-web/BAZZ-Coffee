#!/usr/bin/env python3
"""BAZZ edit template (FFmpeg only, $0).

Turns a silent master into a finished vertical chapter video:
  navy+gold intro card -> master (with burned-in captions) -> navy+gold outro card,
  voice levelled to -16 LUFS, no music, 1080x1920 30 fps H.264 + AAC.

  python3 bazz_edit.py --video master.mp4 --out final.mp4 \
      [--voice voice.wav] [--srt captions.srt] [--rtl] \
      [--title "The Skin Reset"] [--chapter "Chapter 2 · The Gentle Cleanse"] \
      [--cta "bazzbooks.store"] [--intro 2.2] [--outro 2.6] [--cap-pos top|bottom]

Caption and voice times are relative to the master: the script shifts the voice by the
intro length, so lines timed to the master (e.g. step 2 at 5.75 s) still line up.
Fonts (OFL, Google Fonts) are downloaded once to ~/.cache/bazz-fonts.
"""
import argparse, os, shutil, subprocess, sys, tempfile, urllib.request, re

NAVY, NAVY_DEEP, GOLD, CREAM = '0x041a3d', '0x020c20', '0xe2b06e', '0xf5efe6'
W, H, FPS, XF = 1080, 1920, 30, 0.5          # output size, frame rate, crossfade length
FONT_DIR = os.path.expanduser('~/.cache/bazz-fonts')
FONTS = {  # family, weight -> local file
    'title': ('Playfair Display', 600, 'PlayfairDisplay-SemiBold.ttf'),
    'sans': ('Inter', 600, 'Inter-SemiBold.ttf'),
    'arabic': ('Noto Sans Arabic', 600, 'NotoSansArabic-SemiBold.ttf'),
}


def fonts():
    os.makedirs(FONT_DIR, exist_ok=True)
    out = {}
    for key, (fam, wt, fn) in FONTS.items():
        path = os.path.join(FONT_DIR, fn)
        if not os.path.exists(path):
            css_url = 'https://fonts.googleapis.com/css2?family=%s:wght@%d' % (fam.replace(' ', '+'), wt)
            req = urllib.request.Request(css_url, headers={'User-Agent': 'Mozilla/4.0'})   # old UA -> TTF links
            css = urllib.request.urlopen(req, timeout=30).read().decode()
            url = re.search(r'url\((https://[^)]+\.ttf)\)', css).group(1)
            urllib.request.urlretrieve(url, path)
        out[key] = path
    return out


def srt_to_ass(srt, ass, rtl=False, top=True):
    """SRT -> ASS at 1080x1920 so sizes/margins are real pixels. Cream text, soft navy outline + shadow.
    top: in the empty backdrop above her head; bottom: above the platform UI."""
    fam = 'Noto Sans Arabic SemiBold' if rtl else 'Inter SemiBold'
    align, mv = (8, 230) if top else (2, 330)
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,{fam},{86 if rtl else 76},&H00E6EFF5,&H00E6EFF5,&H503D1A04,&H8C200C02,0,0,0,0,100,100,0,0,1,5,6,{align},90,90,{mv},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    def t(s):  # 00:00:01,250 -> 0:00:01.25
        h_, m_, rest = s.strip().split(':'); sec, ms = rest.split(',')
        return f"{int(h_)}:{m_}:{sec}.{ms[:2]}"
    ev = []
    for block in re.split(r'\n\s*\n', open(srt, encoding='utf-8-sig').read().strip()):
        lines = block.strip().splitlines()
        if len(lines) < 2 or '-->' not in lines[1 if lines[0].strip().isdigit() else 0]: continue
        i = 1 if lines[0].strip().isdigit() else 0
        a_, b_ = lines[i].split('-->')
        txt = r'\N'.join(l.strip() for l in lines[i + 1:])
        ev.append(f"Dialogue: 0,{t(a_)},{t(b_)},Cap,,0,0,0,,{{\\fad(180,180)}}{txt}")
    open(ass, 'w', encoding='utf-8').write(head + '\n'.join(ev) + '\n')


def dur(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'default=nw=1:nk=1', path]).decode().strip())


def esc(p):  # path inside a filtergraph
    return p.replace('\\', '/').replace(':', r'\:').replace("'", r"\'")


def text(tmp, name, s):
    p = os.path.join(tmp, name + '.txt')
    open(p, 'w', encoding='utf-8').write(s)
    return esc(p)


def card(label, d, lines, F):
    """navy gradient card, gold rule that draws itself, text that rises and fades in."""
    rw = "max(2\\,560*min(1\\,max(0\\,(t-0.15)/0.7)))"
    g = (f"gradients=s={W}x{H}:r={FPS}:d={d}:c0={NAVY}:c1={NAVY_DEEP}:x0={W//2}:y0=520:x1={W//2}:y1={H}:speed=0.004,"
         f"vignette=PI/5,format=yuv420p,"
         f"drawbox=x=(iw-{rw})/2:y=880:w={rw}:h=4:color={GOLD}:t=fill")
    chain = g
    for i, (txt, font, size, color, y, t0) in enumerate(lines):
        a = f"clip((t-{t0})/0.6\\,0\\,1)"
        chain += (f",drawtext=fontfile='{font}':textfile='{txt}':fontsize={size}:fontcolor={color}:"
                  f"x=(w-text_w)/2:y={y}+24*(1-{a}):alpha={a}")
    fade_out = f",fade=t=out:st={d - 0.35}:d=0.35:color={NAVY_DEEP}" if label == 'o' else ''
    return chain + fade_out + f"[{label}]"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--video', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--voice'); ap.add_argument('--srt'); ap.add_argument('--rtl', action='store_true',
                                                                          help='Kurdish/Arabic-script captions')
    ap.add_argument('--title', default='The Skin Reset'); ap.add_argument('--chapter', default='')
    ap.add_argument('--cta', default='bazzbooks.store'); ap.add_argument('--brand', default='BAZZ')
    ap.add_argument('--intro', type=float, default=2.2); ap.add_argument('--outro', type=float, default=2.6)
    ap.add_argument('--crf', type=int, default=18)
    ap.add_argument('--cap-pos', choices=['top', 'bottom'], default='top', help='caption position (default: above her head)')
    a = ap.parse_args()
    F = fonts(); tmp = tempfile.mkdtemp(prefix='bazz_edit_')
    try:
        vd = dur(a.video)
        # captions as ASS style on top of the master
        sub = ''
        if a.srt:
            ass = os.path.join(tmp, 'c.ass')
            srt_to_ass(a.srt, ass, rtl=a.rtl, top=(a.cap_pos == 'top'))
            sub = f",ass='{esc(ass)}':fontsdir='{esc(FONT_DIR)}'"
        intro = card('i', a.intro, [
            (text(tmp, 'title', a.title), esc(F['title']), 96, GOLD, 740, .25),
            (text(tmp, 'chap', a.chapter or ' '), esc(F['sans']), 44, CREAM, 930, .55)], F)
        outro = card('o', a.outro, [
            (text(tmp, 'brand', a.brand), esc(F['title']), 150, GOLD, 690, .2),
            (text(tmp, 'cta', a.cta), esc(F['sans']), 46, CREAM, 930, .5)], F)
        main_v = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={NAVY_DEEP},"
                  f"fps={FPS},setsar=1,format=yuv420p{sub}[m]")
        x1 = a.intro - XF; x2 = x1 + vd - XF
        graph = ';'.join([intro, outro, main_v,
                          f"[i][m]xfade=transition=fade:duration={XF}:offset={x1}[im]",
                          f"[im][o]xfade=transition=fade:duration={XF}:offset={x2}[v]"])
        total = x2 + a.outro
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', a.video]
        if a.voice:
            cmd += ['-i', a.voice]
            ms = int(round(x1 * 1000))
            graph += (f";[1:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},"
                      f"loudnorm=I=-16:TP=-1.5:LRA=11,apad,atrim=0:{total}[a]")
        else:   # keep a silent stereo track so every platform accepts the file
            graph += f";anullsrc=r=48000:cl=stereo,atrim=0:{total}[a]"
        cmd += ['-filter_complex', graph, '-map', '[v]', '-map', '[a]', '-t', f'{total:.3f}',
                '-c:v', 'libx264', '-preset', 'slow', '-crf', str(a.crf), '-pix_fmt', 'yuv420p', '-r', str(FPS),
                '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.out]
        subprocess.run(cmd, check=True)
        print(f'OK {a.out}  {total:.2f} s  (master starts at {x1:.2f} s)')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
