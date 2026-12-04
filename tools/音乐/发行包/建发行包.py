# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-04 | 第22类二轮：把一首成品做成可投放的「发行包」
"""建发行包.py —— 输入成品母带，输出一个能过 品牌歌判据 B1-B9 的目录。

做四件事（都得真做，不是占位）：
  1) 找副歌入口：0.5 秒窗 RMS 连续 4 秒超过「全曲中位数 +3 dB」的第一个点，前推 0.5 秒
  2) 从副歌入口切 30s / 15s 两版（商单切片必须落在副歌，不能从 0 秒切）
  3) 用立绘合成 1080×1920 竖版封面（含歌名、副歌金句、「可能含有AI生成内容」角标）
  4) 封面 + 30s 音频 → 竖版 MP4（H.264，抖音可直接发）

用法：
  python 建发行包.py --wav <母带.wav> --song 少年模样 --src <歌曲源码.py> \
      --figure <立绘.png> --out <输出目录>
"""
import os, re, sys, wave, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r'F:\Daodao\tools\_py_libs\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe'
FONT = r'C:\Windows\Fonts\msyh.ttc'
FONT_B = r'C:\Windows\Fonts\msyhbd.ttc'


def arg(name, default=''):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def read_wav(path):
    with wave.open(path, 'rb') as w:
        p = w.getparams()
        raw = w.readframes(w.getnframes())
    a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    if p.nchannels > 1:
        a = a.reshape(-1, p.nchannels).mean(axis=1)
    return p, a


def chorus_entry(a, sr):
    """副歌入口（秒）：0.5s 窗 RMS 连续 4s 高于中位数 +3dB。"""
    hop = int(0.5 * sr)
    n = len(a) // hop
    rms = np.array([np.sqrt((a[i * hop:(i + 1) * hop] ** 2).mean() + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms)
    thr = np.median(db) + 3.0
    run = 0
    for i in range(n):
        run = run + 1 if db[i] > thr else 0
        if run >= 8:                       # 连续 8 个 0.5s 窗 = 4 秒
            return max(0.0, (i - 7) * 0.5 - 0.5), float(thr)
    return None, float(thr)


def cut(p, a, sr, start, sec, path):
    i0 = int(start * sr)
    i1 = int((start + sec) * sr)
    seg = a[i0:i1]
    with wave.open(path, 'wb') as w:
        w.setparams(p)
        w.writeframes((seg * 32767).astype('<i2').tobytes())


def lyrics_from_src(src):
    txt = io.open(src, encoding='utf-8').read()
    out = []
    for tag, head in (('主歌', 'VERSES = ['), ('主歌', 'VERSES2 = ['), ('预副歌', 'PRECHORUS = ['),
                      ('副歌', 'CHORUS = ['), ('桥段', 'BRIDGE = [')):
        i = txt.find(head)
        if i < 0:
            continue
        j = txt.find(']', i)
        block = txt[i:j]
        for m in re.finditer(r"\('([^']+)'", block):
            out.append((tag, m.group(1)))
    return out


def make_cover(path, song, hook, figure, out_png):
    W, H = 1080, 1920
    im = Image.new('RGB', (W, H), (232, 244, 244))
    d = ImageDraw.Draw(im)
    for y in range(H):                     # 淡青 → 白 竖向渐变
        k = y / float(H)
        d.line([(0, y), (W, y)], fill=(int(214 + 40 * k), int(238 + 14 * k), int(240 + 10 * k)))
    # 立绘：按高度 62% 等比缩放，底部对齐 1420
    if os.path.exists(figure):
        f = Image.open(figure).convert('RGBA')
        th = int(H * 0.62)
        tw = int(f.width * th / f.height)
        f = f.resize((tw, th), Image.LANCZOS)
        im.paste(f, ((W - tw) // 2, 1420 - th), f)
    # 歌名
    fb = ImageFont.truetype(FONT_B, 132)
    d.text((W // 2, 190), song, font=fb, fill=(32, 58, 60), anchor='mm')
    # 副歌金句（按 18 字换行）
    fs = ImageFont.truetype(FONT, 66)
    line, lines = '', []
    for ch in hook:
        line += ch
        if len(line) >= 12:
            lines.append(line)
            line = ''
    if line:
        lines.append(line)
    y = 330
    for l in lines[:3]:
        d.text((W // 2, y), l, font=fs, fill=(46, 92, 96), anchor='mm')
        y += 92
    # 底部签名 + AIGC 角标（《标识办法》第四条：起始画面显著提示）
    ft = ImageFont.truetype(FONT, 44)
    d.text((W // 2, 1830), '道 · DAO', font=ft, fill=(70, 110, 112), anchor='mm')
    fm = ImageFont.truetype(FONT, 34)
    d.rectangle([W - 450, 40, W - 30, 104], fill=(255, 255, 255))
    d.text((W - 240, 72), '可能含有AI生成内容', font=fm, fill=(60, 60, 60), anchor='mm')
    im.save(out_png)
    return out_png


def make_video(cover, wav, mp4):
    cmd = [FFMPEG, '-y', '-loop', '1', '-i', cover, '-i', wav,
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
           '-pix_fmt', 'yuv420p', '-r', '25',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    return r.returncode == 0, (r.stderr or '')[-300:]


def main():
    wav = arg('--wav'); song = arg('--song'); src = arg('--src')
    fig = arg('--figure'); out = arg('--out')
    if not (wav and song and out):
        print('用法见文件头'); return 1
    os.makedirs(out, exist_ok=True)

    p, a = read_wav(wav)
    sr = p.framerate
    t0, thr = chorus_entry(a, sr)
    if t0 is None:
        print('CHORUS_ENTRY|找不到副歌入口，切片拒绝从 0 秒盲切'); return 2
    print('副歌入口 %.2fs（阈值 %.1f dB）' % (t0, thr))

    full = os.path.join(out, '%s_完整版.wav' % song)
    if not os.path.exists(full):
        import shutil; shutil.copy(wav, full)
    cut(p, a, sr, t0, 30, os.path.join(out, '%s_30s.wav' % song))
    cut(p, a, sr, t0, 15, os.path.join(out, '%s_15s.wav' % song))

    lyr = lyrics_from_src(src) if src and os.path.exists(src) else []
    hook = ''
    if lyr:
        chorus = [t for k, t in lyr if k == '副歌']
        hook = chorus[0] if chorus else lyr[0][1]
        with io.open(os.path.join(out, '%s_歌词.txt' % song), 'w', encoding='utf-8') as f:
            last = None
            for k, t in lyr:
                if k != last:
                    f.write('[%s]\n' % k); last = k
                f.write(t + '\n')

    cover = make_cover(os.path.join(out, '%s_封面.png' % song), song, hook or song, fig,
                       os.path.join(out, '%s_封面.png' % song))
    ok, err = make_video(cover, os.path.join(out, '%s_30s.wav' % song),
                         os.path.join(out, '%s_竖版.mp4' % song))
    print('竖版MV', 'OK' if ok else 'FAIL ' + err)

    with io.open(os.path.join(out, '合规声明.md'), 'w', encoding='utf-8') as f:
        f.write('# 发布合规声明\n'
                '- 本曲为 AI 生成合成内容（AIGC）：视频起始画面右上角已标「可能含有AI生成内容」，请勿裁掉该角标。\n'
                '- 若用于品牌/带货合作，须在标题或正文显著标明「广告」（《互联网广告管理办法》第九条）。\n'
                '- 依据：《人工智能生成合成内容标识办法》（2025-09-01 施行）第四条。\n')
    with io.open(os.path.join(out, '话题清单.txt'), 'w', encoding='utf-8') as f:
        f.write('#道\n#%s\n#AI音乐\n' % song)
    with io.open(os.path.join(out, '合集名.txt'), 'w', encoding='utf-8') as f:
        f.write('道 · 原创曲\n')
    print('发行包已建', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
