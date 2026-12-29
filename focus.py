"""Read a local UTF-8 text log once. Numbered excerpts are for triage, never a pass verdict."""
import argparse
from collections import deque
import os
from pathlib import Path
import re
import sys

FAIL = re.compile(r'\b(?:fail(?:ed|ures?|ing|s)?|errors?|fatal|panic|exception|traceback|warn(?:ings?)?|timeout|skipped|xpass|not ok|aborted)\b|\b[a-z]+(?:error|exception)\b|失败|超时|报错|错误|警告|异常|跳过', re.I)
SENSITIVE = re.compile(r'(?i)authorization|bearer\s|private key|(?:password|passwd|secret|token|api[-_ ]?key|cookie|密码|密钥)["\x27\s]*[:=]|sk-[a-z0-9_-]{10,}|https?://[^/\s]+:[^/\s]+@')
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('file',type=Path)
    g=a.add_mutually_exclusive_group()
    g.add_argument('--contains',help='case-insensitive literal')
    g.add_argument('--lines',help='inclusive interval e.g. 10:40')
    a.add_argument('--context',type=int,default=1)
    a.add_argument('--limit',type=int,default=60,help='maximum displayed lines')
    a.add_argument('--width',type=int,default=360)
    x=a.parse_args()
    if not (0<=x.context<=100 and 1<=x.limit<=10000 and 40<=x.width<=100000):
        a.error('invalid bounds')
    path=x.file
    if os.name=='nt' and (str(path.absolute()).startswith('\\\\') or ':' in path.name):
        a.error('local files only')
    if path.name.lower().startswith(('.env','id_rsa','id_ed25519')) or path.suffix.lower() in {'.key','.pem','.pfx','.kdbx'} or path.name.lower() in ('auth.json','credentials.json') or path.is_symlink() or not path.is_file():
        a.error('select an ordinary, non-sensitive local text log')
    lo=hi=0
    if x.lines is not None:
        if not re.fullmatch(r'\d{1,10}:\d{1,10}',x.lines): a.error('use START:END')
        lo,hi=map(int,x.lines.split(':'))
        if lo<1 or hi<lo: a.error('bad interval')
        x.context=0
    needle=x.contains.casefold() if x.contains else None
    window=deque(maxlen=x.context)
    total=hits=selected=shown=clipped=hidden=through=last=0
    def emit(n,line):
        nonlocal selected,shown,clipped,hidden,last
        if n<=last:return
        last=n
        selected+=1
        if shown>=x.limit:return
        if SENSITIVE.search(line):
            line='[redacted]'
            hidden+=1
        elif len(line)>x.width:
            line=line[:x.width]+' … [clipped]'
            clipped+=1
        print(f'{n}|{line}')
        shown+=1
    with path.open(encoding='utf-8-sig',errors='strict') as f:
        for total,line in enumerate(f,1):
            if '\0' in line: raise ValueError('binary')
            line=line.rstrip('\r\n')
            if not line.isprintable():
                line=re.sub(r'\x1b\[[0-9;]*m','',line)
                line=''.join(c if c.isprintable() or c=='\t' else ' ' for c in line)
            if (lo<=total<=hi if lo else needle in line.casefold() if needle else FAIL.search(line)):
                hits+=1
                for n,prev in window:emit(n,prev)
                through=total+x.context
            if total<=through:emit(total,line)
            window.append((total,line))
    print(f'lines={total} matches={hits} shown={shown} omitted={selected-shown} clipped={clipped} redacted={hidden}')
    if not hits:return 1
    return 3 if selected>shown or clipped or hidden or hi>total else 0
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    try:sys.exit(main())
    except (OSError,ValueError):
        sys.exit('read failed, use local UTF-8 text and verify the original')
