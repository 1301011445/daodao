import importlib
for m in ("scipy","cv2","numpy","PIL"):
    try:
        importlib.import_module(m); print(m,"ok")
    except Exception as e: print(m,"NO",e)
