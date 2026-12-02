import onnxruntime as ort, numpy as np
m = r'F:\Daodao\tools\语音\silero_vad.onnx'
s = ort.InferenceSession(m, providers=['CPUExecutionProvider'])
for i in s.get_inputs():
    print('IN ', i.name, i.shape, i.type)
for o in s.get_outputs():
    print('OUT', o.name, o.shape, o.type)
