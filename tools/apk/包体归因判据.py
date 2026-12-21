# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-21 | 第7类二轮：APK 包体归因/构建残留/对齐/16KB页/签名/清单/根白名单 七条
r"""第7类二轮（Android build-tools 与 apksigner 闭环）落成的可跑判据。依据官方一手资料：
  1) https://developer.android.com/tools/zipalign ：对齐必须在 apksigner 之前；有 .so 用 -P 16（16 KiB 页），
     4 KiB 用 -P 4；-p 已废弃（老工具仍认）；校验用 zipalign -c -p 4 existing.apk；对齐靠改 local header extra。
  2) https://developer.android.com/tools/apksigner ：verify --verbose --print-certs 列 v1/v2/v3 与证书；
     v1/v2/v3 是否启用由 minSdk/maxSdk 决定；-Werr 把告警当错。
  3) https://developer.android.com/guide/practices/page-sizes ：Android 15 起 16 KB 页；有 .so 的包须
     zipalign -c -P 16 -v 4 末行 "Verification successful"。
  4) https://developer.android.com/topic/performance/reduce-apk-size ：lint 不扫 assets/，assets 体积要自己归因。

七条（阈值写死，可独立跑，打印 PASS/FAIL，末行 APKSIZE|...|PASS 或 FAIL）：
  G1 体积归因：按 assets 前缀族归并，单一族占比 <= 20%（找出该裁的那一族）
  G2 构建残留：assets 内 tmp/bak/old 命名文件 + assets/_chk/ 目录，字节占比 <= 0.5%
  G3 4 字节对齐：STORED 项按 zip local header 实算 data 偏移，4 字节对齐率 = 100%，且 zipalign -c -p 4 退出 0
  G4 16KB 页对齐：.so 数 = 0 记 PASS(N/A)；>0 时 zipalign -c -P 16 4 退出 0（工具不支持 -P 记 FAIL）
  G5 签名：apksigner verify v1/v2/v3 全 true、signers=1、RSA >= 2048、证书 SHA-256 与固化值一致
  G6 清单卫生：无 debuggable；allowBackup = false（usesCleartextTraffic 只打印，局域网同步需要）
  G7 根文件白名单：zip 根下非目录文件仅 classes*.dex / resources.arsc / AndroidManifest.xml
"""
import collections
import os
import re
import struct
import subprocess
import sys
import zipfile

APK = sys.argv[1] if len(sys.argv) > 1 else r"F:\Daodao\道.apk"
BT = r"E:\AndroidTools\sdk\build-tools\34.0.0"
AAPT2 = os.path.join(BT, "aapt2.exe")
ZIPALIGN = os.path.join(BT, "zipalign.exe")
APKSIGNER = os.path.join(BT, "apksigner.bat")
JDK = r"E:\AndroidTools\jdk_ext\jdk-17.0.20.1+1"
ENV = dict(os.environ)
ENV["JAVA_HOME"] = JDK
ENV["PATH"] = os.path.join(JDK, "bin") + os.pathsep + ENV.get("PATH", "")

# 2026-12-21 实测 F:\Daodao\道.apk v2.52 的签名证书；换证书必须显式改这里并说明原因
EXPECT_CERT_SHA256 = "2f917342c5074f5875f6cb9fdcf04d4775fd71a41ad3af3ff4c5d182a45eb2af"

TOP_FAMILY_MAX = 0.20
JUNK_MAX = 0.005
JUNK_DIRS = ("assets/_chk/",)
ROOT_OK = re.compile(r"^(classes\d*\.dex|resources\.arsc|AndroidManifest\.xml)$")


def run(cmd, timeout=90):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=ENV, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def family(name):
    """assets 下按「字母前缀族」归并：ride_10.png->ride_、ridefd8.png->ridefd、walk8_3.png->walk8_、expr_0_sad.png->expr_。"""
    base = name.split("/")[-1]
    stem = os.path.splitext(base)[0]
    m = re.match(r"[A-Za-z]+", stem)
    return m.group(0) if m else stem


results = []


def rec(gid, ok, msg):
    results.append((gid, ok))
    print("%s %s | %s" % (gid, "PASS" if ok else "FAIL", msg))


if not os.path.isfile(APK):
    print("G0 FAIL | 找不到 APK：%s" % APK)
    print("APKSIZE|n=7|pass=0|fail=7|FAIL")
    sys.exit(1)

total = os.path.getsize(APK)
z = zipfile.ZipFile(APK)
infos = [i for i in z.infolist() if not i.is_dir()]

# ---------- G1 体积归因 ----------
agg = collections.Counter()
cnt = collections.Counter()
for i in infos:
    if i.filename.startswith("assets/"):
        k = "assets/" + family(i.filename) + "_"
        agg[k] += i.compress_size
        cnt[k] += 1
top = agg.most_common(1)[0]
top_pct = top[1] / float(total)
g1_ok = top_pct <= TOP_FAMILY_MAX
rec("G1", g1_ok, "体积归因 total=%d B assets族=%d 最大=%s %d B(%.1f%%,n=%d) 阈值<=%.0f%% | top3: %s"
    % (total, len(agg), top[0], top[1], 100 * top_pct, cnt[top[0]], 100 * TOP_FAMILY_MAX,
       ", ".join("%s %.1f%%" % (k, 100.0 * v / total) for k, v in agg.most_common(3))))

# ---------- G2 构建残留 ----------
junk = []
for i in infos:
    n = i.filename
    if not n.startswith("assets/"):
        continue
    low = n.lower()
    hit = any(n.startswith(d) for d in JUNK_DIRS) or ("tmp" in low) or low.endswith((".bak", ".old", "~"))
    if hit:
        junk.append((n, i.compress_size))
junk_bytes = sum(s for _, s in junk)
junk_pct = junk_bytes / float(total)
g2_ok = junk_pct <= JUNK_MAX
rec("G2", g2_ok, "构建残留 %d 项 %d B(%.2f%%) 阈值<=%.1f%% | 明细: %s"
    % (len(junk), junk_bytes, 100 * junk_pct, 100 * JUNK_MAX,
       "; ".join("%s=%d" % (n.replace("assets/", ""), s) for n, s in sorted(junk, key=lambda x: -x[1])[:8])))

# ---------- G3 4 字节对齐（local header 实算） ----------
misaligned, stored, f = [], 0, open(APK, "rb")
try:
    for i in infos:
        if i.compress_type != zipfile.ZIP_STORED:
            continue
        stored += 1
        f.seek(i.header_offset)
        hdr = f.read(30)
        if len(hdr) != 30 or hdr[:4] != b"PK\x03\x04":
            misaligned.append((i.filename, -1))
            continue
        _, _, _, _, _, _, _, _, _, nl, el = struct.unpack("<IHHHHHIIIHH", hdr)
        data_off = i.header_offset + 30 + nl + el
        if data_off % 4:
            misaligned.append((i.filename, data_off % 4))
finally:
    f.close()
rc_align, out_align = run([ZIPALIGN, "-c", "-p", "4", APK])
_al = [l for l in out_align.splitlines() if l.strip()]
g3_ok = (len(misaligned) == 0) and stored > 0 and rc_align == 0
rec("G3", g3_ok, "4字节对齐 STORED=%d 本地头错位=%d zipalign -c -p 4 退出=%d | %s"
    % (stored, len(misaligned), rc_align, (_al[-1] if _al else "")[:60]))

# ---------- G4 16KB 页对齐 ----------
so = [i.filename for i in infos if i.filename.endswith(".so")]
if not so:
    rec("G4", True, "16KB页对齐 .so 数=0 → PASS(N/A)；本包无 native 库，不触发 16 KiB 页对齐要求")
else:
    rc16, out16 = run([ZIPALIGN, "-c", "-P", "16", "-v", "4", APK])
    tail = (out16.strip().splitlines() or [""])[-1][:60]
    unsupported = ("Unknown option" in out16) or ("unknown option" in out16) or ("-P" in out16 and rc16 != 0 and not tail)
    g4_ok = (rc16 == 0) and ("Verification succes" in out16 or "Verification succes" in tail or "successful" in out16.lower())
    rec("G4", g4_ok, "16KB页对齐 .so 数=%d zipalign -c -P 16 退出=%d 工具支持-P=%s | %s"
        % (len(so), rc16, not unsupported, tail))

# ---------- G5 签名 ----------
rc_s, out_s = run([APKSIGNER, "verify", "--verbose", "--print-certs", APK])
kv = {}
for line in out_s.splitlines():
    if ":" in line:
        k, v = line.split(":", 1)
        kv[k.strip()] = v.strip()
v1 = kv.get("Verified using v1 scheme (JAR signing)", "").lower() == "true"
v2 = kv.get("Verified using v2 scheme (APK Signature Scheme v2)", "").lower() == "true"
v3 = kv.get("Verified using v3 scheme (APK Signature Scheme v3)", "").lower() == "true"
signers = kv.get("Number of signers", "0")
alg = kv.get("Signer #1 key algorithm", "")
bits = int(re.sub(r"\D", "", kv.get("Signer #1 key size (bits)", "0")) or 0)
sha = kv.get("Signer #1 certificate SHA-256 digest", "")
g5_ok = (rc_s == 0 and out_s.lstrip().startswith("Verifies") and v1 and v2 and v3
         and signers == "1" and alg == "RSA" and bits >= 2048 and sha == EXPECT_CERT_SHA256)
rec("G5", g5_ok, "签名 verifies=%s v1=%s v2=%s v3=%s signers=%s %s/%d 证书SHA256=%s 与固化一致=%s"
    % (rc_s == 0 and out_s.lstrip().startswith("Verifies"), v1, v2, v3, signers, alg, bits, sha[:16] + "…", sha == EXPECT_CERT_SHA256))

# ---------- G6 清单卫生 ----------
rc_m, out_m = run([AAPT2, "dump", "xmltree", APK, "--file", "AndroidManifest.xml"])
have_dbg = bool(re.search(r"debuggable\(0x[0-9a-f]+\)=true", out_m))
m_ab = re.search(r"allowBackup\(0x[0-9a-f]+\)=(true|false)", out_m)
m_ct = re.search(r"usesCleartextTraffic\(0x[0-9a-f]+\)=(true|false)", out_m)
allow_backup = m_ab.group(1) if m_ab else "未写(默认true)"
cleartext = m_ct.group(1) if m_ct else "未写(默认false)"
g6_ok = (rc_m == 0) and (not have_dbg) and (allow_backup == "false")
rec("G6", g6_ok, "清单卫生 debuggable=%s allowBackup=%s(要求false) usesCleartextTraffic=%s(局域网同步需要,仅记录)"
    % (have_dbg, allow_backup, cleartext))

# ---------- G7 根文件白名单 ----------
root_files = sorted(i.filename for i in infos if "/" not in i.filename)
extra_root = [n for n in root_files if not ROOT_OK.match(n)]
g7_ok = len(extra_root) == 0 and any(n.startswith("classes") and n.endswith(".dex") for n in root_files)
rec("G7", g7_ok, "根文件白名单 %s 越界=%s" % (root_files, extra_root))

npass = sum(1 for _, ok in results if ok)
nfail = len(results) - npass
print("APKSIZE|n=%d|pass=%d|fail=%d|%s" % (len(results), npass, nfail, "PASS" if nfail == 0 else "FAIL"))
sys.exit(0 if nfail == 0 else 1)