# 程序版本：v1.0 | 2026-12-23 | 第42类 语音档案参数边界判据：音色池>=2、voice id 合法、rate/pitch 在 edge-tts 取值域内、无自定义 SSML、有回退链、/tts 首字延迟<=150ms
# 用法: E:\Python313\python.exe -X utf8 F:\Daodao\tools\语音\语音档案判据.py [--json]
# 输出末行: VOICEPROFILE|checks=8|pass=..|fail=..|PASS|FAIL
import io, json, os, re, sys, time, urllib.request, urllib.parse, statistics

CS = r"F:\Daodao\src\桌面分身\pet.cs"
res = []


def add(name, ok, detail):
    res.append({"id": name.split(" ")[0], "ok": bool(ok), "detail": detail})


def main():
    src = io.open(CS, "r", encoding="utf-8", errors="replace").read() if os.path.exists(CS) else ""
    add("V1 音色池>=2", src.count("const string VOICE_") >= 2 and "zh-CN-YunxiaNeural" in src and "zh-CN-XiaoxiaoNeural" in src,
        "VOICE_常量=%d 少年声=%s 自然声=%s" % (src.count("const string VOICE_"), "YunxiaNeural" in src, "XiaoxiaoNeural" in src))

    ids = re.findall(r'"(zh-(?:CN|HK|TW)-[A-Za-z0-9]+Neural)"', src)
    uniq = sorted(set(ids))
    bad = [v for v in uniq if not re.match(r"^zh-(CN|HK|TW)-[A-Za-z]+Neural$", v)]
    add("V2 voice id 全合法", len(uniq) >= 3 and not bad, "unique=%d bad=%s" % (len(uniq), bad))

    m = re.search(r"string CurRate\(\)\s*\{(.*?)\n\s*\}", src, re.S)
    rates = [x for x in re.findall(r'return\s+"([+-]\d+)%"', m.group(1))] if m else []
    rv = [int(x) for x in rates]
    add("V3 CurRate 档位在 -50%..+100%", (not m) is False and len(rv) >= 5 and all(-50 <= v <= 100 for v in rv),
        "档位=%s" % rates)

    m2 = re.search(r"string CurPitch\(string text\)\s*\{(.*?)\n\s*\}", src, re.S)
    pm = m2.group(1) if m2 else ""
    base = [int(x) for x in re.findall(r"hz\s*=\s*(-?\d+)\s*;", pm)]
    adds = [int(x) for x in re.findall(r"hz\s*\+=\s*(-?\d+)\s*;", pm)]
    lo = (min(base) if base else 0) + (min([0] + adds))
    hi = (max(base) if base else 0) + (max([0] + adds))
    add("V4 CurPitch 叠加后在 ±50Hz 内", bool(pm) and -50 <= lo and hi <= 50, "base=%s adds=%s 范围=[%d,%d]Hz" % (base, adds, lo, hi))

    ok_guard = "NudgeRate" in src and "rate[0] != '+'" in (src[src.find("string NudgeRate"): src.find("string NudgeRate") + 500] if "string NudgeRate" in src else "")
    add("V5 NudgeRate 有格式守卫", ok_guard, "NudgeRate=%s guard=%s" % ("NudgeRate" in src, ok_guard))

    edge_block = src[src.find("from edge_tts import Communicate"): src.find("from edge_tts import Communicate") + 600] if "from edge_tts import Communicate" in src else ""
    add("V6 不向 edge-tts 传自定义 SSML", ("<speak" not in src and "ssml" not in edge_block.lower()), "speak标签=%s edge块ssml=%s" % ("<speak" in src, "ssml" in edge_block.lower()))

    n_fb = len(re.findall(r"回退|兜底", src))
    add("V7 有合成器回退链(edge→SAPI/本地)", ("sapiWavSp" in src or "EnsureSapi" in src) and n_fb >= 3, "sapi=%s 回退/兜底提及=%d" % ("sapiWavSp" in src, n_fb))

    # V8 真测 /tts 首字延迟（中位，3 次）
    lat = []
    err = ""
    for i in range(3):
        try:
            t0 = time.time()
            u = "http://127.0.0.1:8848/tts?t=" + urllib.parse.quote("自检一句话")
            with urllib.request.urlopen(u, timeout=20) as r:
                b = r.read()
            dt = (time.time() - t0) * 1000
            if len(b) > 2048:
                lat.append(dt)
            else:
                err = "bytes=%d" % len(b)
        except Exception as e:
            err = str(e)[:60]
        time.sleep(0.2)
    med = statistics.median(lat) if lat else -1
    add("V8 /tts 首字延迟<=150ms", len(lat) == 3 and med <= 150, "3次=%s 中位=%.0fms%s" % (["%.0f" % x for x in lat], med, (" err=" + err) if err else ""))

    p = sum(1 for r in res if r["ok"])
    f = len(res) - p
    if "--json" in sys.argv:
        print(json.dumps({"checks": len(res), "pass": p, "fail": f, "items": res}, ensure_ascii=False))
    for r in res:
        print(("PASS " if r["ok"] else "FAIL ") + r["id"] + " | " + r["detail"])
    print("VOICEPROFILE|checks=%d|pass=%d|fail=%d|%s" % (len(res), p, f, "PASS" if f == 0 else "FAIL"))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())