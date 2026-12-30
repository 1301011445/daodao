# -*- coding: utf-8 -*-
import io, re, base64, os, sys
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()

def array_span(name):
    i = t.find('var ' + name)
    if i < 0:
        i = t.find(name + ' =')
    j = t.find('[', i)
    depth = 0
    k = j
    while k < len(t):
        c = t[k]
        if c == '[':
            depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0:
                break
        k += 1
    return j, k + 1

out = r'F:\Daodao\_tmp\sp12_probe'
os.makedirs(out, exist_ok=True)
a, b = array_span('FACES')
seg = t[a:b]
uris = re.findall(r'"data:image/(\w+);base64,([^"]+)"', seg)
print('FACES n=', len(uris))
for i, (fmt, b64) in enumerate(uris):
    data = base64.b64decode(b64)
    fn = os.path.join(out, 'FACES_%02d.%s' % (i, fmt))
    open(fn, 'wb').write(data)
    print(i, fmt, len(data), b64[:24])

# WPN arrays
for nm in ['WPN_AX', 'WPN_AY']:
    i = t.find('var ' + nm)
    print(t[i:t.find(';', i) + 1])
    print('  at char', i)
# find where DAO html has FACES used for drawing
for m in re.finditer(r'FACES', t):
    s = t[m.start()-60:m.start()+80].replace('\n', ' ')
    if 'FACES_USE' not in s:
        print('USE:', s)
