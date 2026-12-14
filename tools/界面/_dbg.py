import io,re
txt=io.open(r"F:\Daodao\src\桌面分身\pet.cs",encoding="utf-8",errors="ignore").read()
i=txt.find("CreateDIBSection(alphaMemDc")
print(repr(txt[i-120:i+900]))
print("--- guard regex ---", bool(re.search(r"if\s*\(\s*alphaDib\s*==\s*IntPtr\.Zero\s*\|\|\s*alphaDibBits\s*==\s*IntPtr\.Zero\s*\)\s*\{?[\s\S]{0,800}?return\s*;",txt)))
