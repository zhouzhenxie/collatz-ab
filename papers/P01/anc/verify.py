"""Verify a fresh temporary copy of the supplied research supplement."""
import argparse,os,shlex,subprocess,sys,shutil,json,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parent
py=sys.executable
def prepare(d):
    shutil.copytree(ROOT,d)
    for key,value in json.loads((d/'records.json').read_text()).items():
        f=(d/key).resolve()
        if not f.is_relative_to(d) or f.exists():
            raise ValueError(key)
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(value.encode('utf-8'))
    for manifest in sorted(d.rglob('*SHA256SUMS')):
        for row in manifest.read_text().splitlines():
            digest,name=row.split('  ',1)
            p=(manifest.parent/name).resolve()
            if not p.is_relative_to(d) or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
                raise ValueError('Checksum mismatch: '+name)
    print('All component manifest checks passed.',flush=True)
def run(d,*args,compare=None):
    print(d.name,*args,flush=True)
    out=subprocess.check_output(args,cwd=d) if compare else None
    if compare:
        if out.splitlines()!=(d/compare).read_bytes().splitlines():
            raise RuntimeError(compare)
        print(out.decode(),end='',flush=True)
    else:
        subprocess.run(args,cwd=d,check=True)
def primary_six(d,workers):
    src=d/'b6_certificate'
    w=d/'primary_six_replay'
    w.mkdir()
    for name in ['b6_batch.cpp','reachable.hpp','fine_reachable.hpp','run_b6.py','summarize_b6.py']:
        shutil.copyfile(src/name,w/name)
    def flags(*args):
        return shlex.split(subprocess.check_output(['python3-config',*args],text=True))
    run(w,'g++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-UNDEBUG',
        '-Wall',*flags('--includes'),'b6_batch.cpp',*flags('--embed','--ldflags'),'-o','b6_batch')
    run(w,py,'-B','run_b6.py',str(workers))
    run(w,py,'-B','summarize_b6.py','b6_checkpoints',compare='../b6_certificate/primary_summary.txt')
    paths=list((w/'b6_checkpoints').glob('*.done'))
    if len(paths)!=133: raise ValueError('Incomplete set of partitions.')
    for p in paths:
        q=src/'b6_checkpoints'/p.name
        if p.read_bytes().splitlines()[:-1]!=q.read_bytes().splitlines()[:-1]:
            raise ValueError(p.name)
    print('All 133 primary six-term partitions match except timings.',flush=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',nargs='?',choices=['records','short','smoke','full','unpack'],default='records')
    parser.add_argument('--workers',type=int,choices=[1,2,3,4],default=2)
    parser.add_argument('--destination',type=Path)
    args=parser.parse_args()
    os.environ.pop('PYTHONOPTIMIZE',None)
    os.environ['PYTHONDONTWRITEBYTECODE']='1'
    if args.mode=='unpack':
        if not args.destination: parser.error('give a fresh --destination')
        d=args.destination.resolve()
        if d.is_relative_to(ROOT) or d.exists(): parser.error('use a new directory outside the supplement')
        prepare(d)
        return
    with TemporaryDirectory(prefix='path-replay-') as temp:
        d=Path(temp).resolve()/'trial'
        prepare(d)
        run(d,py,'-B','verify_release.py','--check-six-records')
        run(d/'b7_certificate',py,'-B','verify_records.py')
        if args.mode!='records':
            run(d/'support',py,'-B','check.py',compare='checks.txt')
            run(d/'support',py,'-B','verify_minimum.py')
            run(d,'g++','-O3','-std=c++17','-UNDEBUG','both_ends.cpp','-o','both_ends')
            run(d,py,'-B','check_both.py')
            run(d/'support','sh','run_add.sh')
        if args.mode=='smoke':
            run(d/'b6_certificate'/'fixed',py,'-B','reproduce.py','--smoke')
            run(d/'b7_certificate',py,'-B','replay.py','--smoke')
        if args.mode=='full':
            run(d,py,'-B','verify_release.py')
            primary_six(d,args.workers)
            run(d/'b7_certificate',py,'-B','replay.py','--workers',str(args.workers))
        print('Passed replay level:',args.mode,flush=True)
if __name__=='__main__': main()
