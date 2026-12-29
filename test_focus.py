"""Offline tests. Only temporary synthetic data; no calls to a model."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys, time, re
root=Path(__file__).resolve().parent
program=root/'focus.py'
def probe(*args,code=0):
    p=subprocess.run([sys.executable,'-I','-B',str(program),str(f),*args],capture_output=True,encoding='utf8',timeout=8)
    assert p.returncode==code,(args,p.returncode,p.stdout[-180:],p.stderr[-100:])
    return p.stdout
with TemporaryDirectory() as temp:
    d=Path(temp)
    f=d/'日志.txt'
    rows=['ERROR E001','before','pass','Failure F02','失败 F03','after','pass','pass','警告 W04']
    f.write_text('\r\n'.join(rows),encoding='utf-8-sig',newline='')
    s=probe()
    assert re.findall(r'(?m)^(\d+)\|',s)==list('12345689') and 'matches=4' in s
    assert 'omitted=5' in probe('--limit','3',code=3)
    assert '4|Failure F02' in probe('--lines','4:4')
    assert 'matches=0' in probe('--contains','[.*',code=1)
    assert 'matches=1' in probe('--contains','F03')
    assert 'omitted=0' in probe('--lines','8:10',code=3)
    probe('--lines','4:1',code=2)
    probe('--context','-1',code=2)
    f.write_text('FAIL\npassword=DEMO_SECRET\nok\nerror '+'x'*70000,encoding='utf8')
    s=probe(code=3)
    assert 'DEMO_SECRET' not in s and 'clipped=1 redacted=1' in s
    f.write_bytes(b'\xff\xfe')
    probe(code=1)
    f.write_text('all green',encoding='utf8')
    assert 'matches=0' in probe(code=1)
    f.write_text('\x1b[31mFAIL\x1b[0m\nValueError\nnot ok 21',encoding='utf8')
    assert 'matches=3' in probe()
    f=d/'.env'
    f.write_text('error test',encoding='utf8')
    probe(code=2)
    f=d/'large.log'
    with f.open('w',encoding='utf8') as w:
        for i in range(1,100001):
            w.write(('FAIL' if i in (1,50000,50001,100000) else 'ok')+f' step {i}\n')
    start=time.perf_counter()
    s=probe()
    assert all(f'{i}|FAIL step {i}' in s for i in (1,50000,50001,100000))
    assert 'lines=100000 matches=4 shown=8 omitted=0' in s
    print('log tests passed, 100000 lines',f'{time.perf_counter()-start:.3f}s',f.stat().st_size,'bytes ->',len(s.encode()),'bytes')
