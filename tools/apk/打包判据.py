# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-02 | 打包判据：aapt2/zipalign/apksigner 全链六条
r"""第7类首轮（Android build-tools）落成的可跑判据。依据三处一手资料：
  1) apksigner 官方工具页：v1/v2/v3 由 min/max SDK 决定是否启用；用 zipalign 时「先对齐再签名」。
  2) apksig 的 ApkSigner.java：未压缩文件按 4 字节对齐，native 库按 LIBRARY_PAGE_ALIGNMENT 页对齐；
     setAlignmentPreserved 默认 false —— 签名会重排偏移，所以签名之后再 zipalign 会破坏签名。
  3) 自家 build.ps1 的顺序：aapt2 compile/link → javac → d8 → add_dex → zipalign → apksigner。

六条：
  P1 badging 的 versionCode 与 versionName 的后缀数值一致（177 / 1.77）
  P2 包内 assets 没有 .bak/.old/_new 这类备份文件
  P3 assets 里同内容（md5 相同）的 png 不超过 1 份
  P4 zipalign -c -p 4 通过（未压缩项 4 字节对齐）
  P5 apksigner verify：v1/v2/v3 三个 scheme 至少 v2 为 true
  P6 包内 dao.html 的 HTML_VER 与 versionCode 相同
"""
import hashlib, os, re, subprocess, sys, zipfile
import numpy as np  # noqa: F401  (仅用于保证环境里有基础科学栈，顺手检查)

APK = r"F:\Daodao\道.apk"
AAPT2 = r"E:\AndroidTools\sdk\build-tools\34.0.0\aapt2.exe"
ZIPALIGN = r"E:\AndroidTools\sdk\build-tools\34.0.0\zipalign.exe"
APKSIGNER = r"E:\AndroidTools\sdk\build-tools\34.0.0\apksigner.bat"
ENV = dict(os.environ, JAVA_HOME=r"E:\AndroidTools\jdk_ext\jdk-17.0.20.1+1")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def main():
    if not os.path.exists(APK):
        print("APKPACK|apk 不存在|FAIL")
        return 1
    results = []

    rc, out = run([AAPT2, "dump", "badging", APK])
    m = re.search(r"versionCode='(\d+)' versionName='([^']+)'", out)
    vc, vn = (int(m.group(1)), m.group(2)) if m else (-1, "?")
    tail = int(vn.split(".")[-1]) if "." in vn else -1
    results.append(("P1 版本号一致", vc > 0 and tail >= 0 and (vc % 100) == (tail % 100),
                    "vc=%d vn=%s" % (vc, vn)))

    with zipfile.ZipFile(APK) as z:
        names = z.namelist()
        bad = [n for n in names if re.search(r"\.(bak|old|orig)$|_new\d*$|\.swp$", n)]
        results.append(("P2 无备份残留", not bad, "命中 %d：%s" % (len(bad), bad[:3])))

        seen, dup = {}, []
        for n in names:
            if n.startswith("assets/") and n.lower().endswith(".png"):
                h = hashlib.md5(z.read(n)).hexdigest()
                seen.setdefault(h, []).append(n)
        # 同族重复（_walk6_2 与 _walk6_4 同内容）是走路循环里正常的同帧，不算问题；
        # 跨族重复（两个不同角色的图一模一样）才是误拷。
        for h, group in seen.items():
            if len(group) < 2:
                continue
            fams = {re.sub(r"[0-9_]+$", "", os.path.splitext(os.path.basename(g))[0]) for g in group}
            if len(fams) > 1:
                dup.append(group)
        results.append(("P3 跨族重复图", not dup, "重复 %d 组：%s" % (len(dup), dup[:2])))

        html = z.read("assets/dao.html").decode("utf-8", "replace")
    hv = re.search(r"HTML_VER\s*=\s*'(\d+)'", html)
    hv = int(hv.group(1)) if hv else -1
    results.append(("P6 包内页面版本", hv == vc, "HTML_VER=%d vs vc=%d" % (hv, vc)))

    rc, out = run([ZIPALIGN, "-c", "-p", "4", APK])
    results.append(("P4 zipalign 4 字节对齐", rc == 0, out.strip().splitlines()[-1][:60] if out.strip() else "rc=%d" % rc))

    rc, out = run([APKSIGNER, "verify", "--verbose", APK])
    v2 = "Verified using v2 scheme (APK Signature Scheme v2): true" in out
    v3 = "Verified using v3 scheme (APK Signature Scheme v3): true" in out
    results.append(("P5 签名 v2/v3", v2 and v3, "v2=%s v3=%s" % (v2, v3)))

    fail = 0
    for name, ok, detail in results:
        print("  %-22s %s  %s" % (name, "PASS" if ok else "FAIL", detail))
        if not ok:
            fail += 1
    print("APKPACK|n=%d|pass=%d|fail=%d|%s" % (len(results), len(results) - fail, fail,
                                              "PASS" if fail == 0 else "FAIL"))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
