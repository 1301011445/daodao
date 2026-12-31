# -*- coding: utf-8 -*-
# v2.60 Q-202 自动化测试用假 edge_tts：第 1 次 save 抛 “No audio was received”，第 2 次成功写出 >2048B 文件
import os

STATE = r"F:\Daodao\_tmp\v260_tts_test\state.txt"


def _read():
    try:
        return open(STATE, "r", encoding="utf-8").read().strip()
    except Exception:
        return "fail_once"


def _write(s):
    open(STATE, "w", encoding="utf-8").write(s)


class Communicate:
    def __init__(self, text, voice, rate="+0%", pitch="+0Hz"):
        self.text = text
        self.voice = voice

    async def save(self, path):
        mode = _read()
        n = 0
        try:
            n = int(mode.split(":")[1])
        except Exception:
            n = 0
        attempt = n + 1
        if mode.startswith("always"):
            _write("always:%d" % attempt)
            raise Exception("No audio was received. Please verify that your parameters are correct.")
        if mode.startswith("fail_once") and attempt == 1:
            _write("fail_once:%d" % attempt)
            raise Exception("No audio was received. Please verify that your parameters are correct.")
        _write("fail_once:%d" % attempt)
        with open(path, "wb") as f:
            f.write(b"ID3" + b"\x00" * 5000)
