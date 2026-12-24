# bitta belgi yoki hammasi:  /tmp/bv/bin/python -I ishla.py [nom ...]
import bpy, sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); sys.dont_write_bytecode = True
import traceback, importlib
R = {}
for m in ('mollar', 'tirik', 'amallar', 'mulk'):
    if os.path.exists(f'{D}/{m}.py'):
        for f in importlib.import_module(m).HAMMASI: R[f.__name__] = f
n = sys.argv[1:] or list(R)
if n == ['--royxat']: print(' '.join(R)); sys.exit()
os.makedirs('/tmp/belgi', exist_ok=True)
for x in n:
    try: R[x]()
    except Exception: print('XATO', x); traceback.print_exc()
