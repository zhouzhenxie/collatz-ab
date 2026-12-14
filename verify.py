"""Rebuild the nine papers and replay bounded tests, without launching historical searches."""
from pathlib import Path as P
from concurrent.futures import ThreadPoolExecutor
from subprocess import run, check_output
import re,sys,hashlib,tempfile
base=P(__file__).resolve().parent
def task(cmd,path,env=None):
 p=run(cmd,cwd=path,env=env,capture_output=True,timeout=300)
 if p.returncode:
  print(p.stdout.decode()[-600:]+p.stderr.decode()[-1400:])
  p.check_returncode()
 return p.stdout.decode()
def compile_one(p):
 with tempfile.TemporaryDirectory() as x:
  dest=P(x)
  cmd=['tectonic','--untrusted','--keep-logs','-o',str(dest),'main.tex']
  if '--offline' in sys.argv: cmd.insert(1,'--only-cached')
  task(cmd,p)
  pdf=dest/'main.pdf'
  log=(dest/'main.log').read_text()
  flags=re.findall('.*(?:undefined|Overfull|Missing character|multiply defined|Rerun to|Token not allowed|destination with the same|Font Warning).*',log)
  if flags:raise RuntimeError(flags)
  def layout(f):return check_output(['pdftotext','-layout',str(f),'-'])
  body=layout(pdf)
  if body!=layout(p/(p.name+'.pdf')): raise ValueError(p.name+' PDF text mismatch with bundled edition. Check font and TeX versions.')
  assert b'??' not in body and b'OpenAI Codex' in body,p
  return f'{p.name}  {body.count(bytes([12])):2} pp   MATCH   {hashlib.sha256(body).hexdigest()}'
def finite(f):
 cmd=[sys.executable,'-B',f.name]
 if f.name=='replay.py':cmd+=[str(base/'history'/'collatz-switching-phase18-certificates.zip')]
 if f.parent.parent.name=='P01':cmd+=['records']
 o=task(cmd,f.parent)
 return 'PASS '+str(f.relative_to(base))+'\n'+o.strip()+'\n'
if __name__=='__main__':
 if not __debug__: raise RuntimeError('Run Python with assertions enabled')
 papers=sorted(base.glob('papers/P0[1-9]'));assert len(papers)==9
 tests=sorted(f for p in papers for f in (p/'checks').glob('*.py') if f.name!='run.py')
 tests += [base/'papers'/key/'anc/verify.py' for key in ('P01','P08')]
 with ThreadPoolExecutor(max_workers=3) as pool:
  if '--tests-only' not in sys.argv:
   print('Fresh builds, page count and SHA-256 of pdftotext -layout output')
   for item in pool.map(compile_one,papers):print(item,flush=True)
  if '--build-only' not in sys.argv:
   print('Finite checks. Counts include scripts run in separate folders.')
   for note in pool.map(finite,tests):print(note,flush=True)
   print(len(tests),'Python checks passed.')
   print('P01 records only. See papers/P01/anc/README.txt for the full searches. The P02 replay does not repeat either exhaustive search.')
