import sys; sys.path.insert(0,'.')
from gen_sch import parse, unq
from design import BOARDS
import tempfile, subprocess, os
S=tempfile.mkdtemp()+'/'
for b in BOARDS:
    subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadsexpr','-o',S+b['name']+'.net',os.path.join(os.path.dirname(__file__),'..',b['name'],b['name']+'.kicad_sch')],check=True,capture_output=True)
for b in BOARDS:
    exp={}
    for c in b['comps']:
        for p,n in c['pins'].items():
            if n: exp.setdefault(n,set()).add(f"{c['ref']}.{p}")
    t=parse(open(S+b['name']+'.net').read())
    nets=next(e for e in t if isinstance(e,list) and e[0]=='nets')
    got={}
    for n in nets[1:]:
        name=unq(next(k for k in n if isinstance(k,list) and k[0]=='name')[1]).lstrip('/')
        nodes={f"{unq(k[1][1])}.{unq(k[2][1])}" for k in n if isinstance(k,list) and k[0]=='node'}
        nodes={x for x in nodes if not x.startswith('#')}
        if nodes: got[name]=nodes
    ok=True
    for n,s in exp.items():
        if got.get(n)!=s: ok=False; print(b['name'],'DIF',n,'esperado',sorted(s),'obtido',sorted(got.get(n,[])))
    extra=set(got)-set(exp)
    for n in extra:
        if not n.startswith('unconnected') and not n.startswith('Net-('): ok=False; print('extra',n,got[n])
        elif len(got[n])>1: ok=False; print('extra multi',n,got[n])
    print(b['name'],'OK' if ok else 'FALHOU', len(exp),'redes')
