#!/usr/bin/env python3
"""Verify every captured source-branch file against its preserved destination."""
from pathlib import Path
import argparse,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def tree(ref):
    out={}
    for row in git('ls-tree','-r','-z','--full-tree',ref).split(b'\0'):
        if not row:continue
        meta,path=row.split(b'\t',1);mode,kind,sha=meta.decode().split()
        if kind!='blob':raise ValueError('Unsupported source entry '+path.decode())
        out[path.decode()]=(mode,sha)
    return out

def index():
    out={}
    for row in git('ls-files','--stage','-z').split(b'\0'):
        if not row:continue
        meta,path=row.split(b'\t',1);mode,sha,stage=meta.decode().split()
        if stage!='0':raise ValueError('Unresolved index entry '+path.decode())
        out[path.decode()]=(mode,sha)
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--index',action='store_true',help='Check staged files before committing.')
    args=parser.parse_args();audit=json.loads((ROOT/'docs/CONTENT_PRESERVATION.json').read_text());current=index() if args.index else tree('HEAD');failures=[];total=0
    for source in audit['sources']:
        expected=tree(source['commit']);records={row['source']:row for row in source['files']}
        if set(expected)!=set(records):failures.append(source['branch']+': incomplete source inventory')
        for path,(mode,sha) in expected.items():
            row=records.get(path,{})
            if row.get('blob')!=sha or row.get('mode')!=mode or current.get(row.get('destination'))!=(mode,sha):failures.append(source['branch']+': '+path)
            total+=1
        if not args.index and subprocess.run(['git','merge-base','--is-ancestor',source['commit'],'HEAD'],cwd=ROOT).returncode:failures.append(source['branch']+': source commit absent from main ancestry')
    result={'source_branches':len(audit['sources']),'source_file_entries_checked':total,'failures':failures,'status':'passed' if not failures else 'failed'}
    print(json.dumps(result,indent=2));return bool(failures)
if __name__=='__main__':sys.exit(main())
