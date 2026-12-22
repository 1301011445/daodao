import sqlite3, os, shutil, ctypes, ctypes.wintypes as wt, hashlib, base64

class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wt.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

def dpapi_decrypt(data):
    blob_in = DATA_BLOB(len(data), ctypes.create_string_buffer(data, len(data)))
    blob_out = DATA_BLOB()
    ok = ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out))
    if not ok:
        raise OSError("CryptUnprotectData failed %d" % ctypes.GetLastError())
    out = ctypes.string_at(blob_out.pbData, blob_out.cbData)
    ctypes.windll.kernel32.LocalFree(blob_out.pbData)
    return out

src = os.path.expandvars(r"%LOCALAPPDATA%\Doubao\User Data\aha\users\3577ece9622acc702a58cc317c5d7ac7\profile_explorer\Network\Cookies")
tmp = os.path.expandvars(r"%TEMP%\ck_dec.db")
shutil.copy(src, tmp)
c = sqlite3.connect(tmp)
rows = c.execute("select host_key,name,encrypted_value,value from cookies where host_key like '%goofish%' limit 30").fetchall()
print("rows", len(rows))
for h, n, ev, v in rows[:6]:
    print(h, n, ev[:3], len(ev), "plain", len(v))
# 尝试 DPAPI(peanuts)
try:
    key = dpapi_decrypt(b"peanuts")
    print("dpapi peanuts ok len", len(key))
except Exception as e:
    print("dpapi peanuts err", e); key = None
try:
    from Crypto.Cipher import AES
    print("pycryptodome ok")
except Exception as e:
    print("no pycryptodome", e)