"""Windows local pair routing. No Drive API, recursive scan, copy fallback or unlink."""
import sys, json, re, stat, ctypes as C
from contextlib import ExitStack
from pathlib import Path
import Recurring as core
c,m,check=core.c,core.m,core.check
ROOT=None
IDS={}
class Rename(C.Structure):
    _fields_=[('replace',m.DWORD),('root',m.HANDLE),('size',m.DWORD),('name',C.c_wchar*512)]
rename_info=m.api('SetFileInformationByHandle',m.HANDLE,C.c_int,m.HANDLE,m.DWORD)
def rename(h,to):
    arg=Rename()
    arg.name=str(to)
    arg.size=len(str(to).encode('utf-16-le'))
    m.require(rename_info(h,3,C.byref(arg),C.sizeof(arg)))

def folders():
    check(c.root==ROOT and m.directory(m.BASE)==m.rootid)
    for child,ident in IDS.items():
        check(m.directory(ROOT/child)==ident)
    check(len(set(IDS.values()))==3)

def pair(ref,op,plan=None,move=False):
    check(re.fullmatch(c.pattern,ref) and op in ('Approved','Cleanup','Restore'))
    folders()
    src,dst=(ROOT/'Cleanup',ROOT) if op=='Restore' else (ROOT,ROOT/op)
    c.unique_pair(src,ref)
    todo=[]
    blobs=[]
    observed=[]
    with ExitStack() as locks:
        vol=m.directory_pin(locks,ROOT.parent)
        for sub in IDS:m.directory_pin(locks,ROOT/sub,vol)
        for i,(suffix,limit) in enumerate([(c.pdfname(ref),2000000),(ref+'-Handoff.txt',1000000)]):
            a,b=src/suffix,dst/suffix
            at_source=m.exists(a)
            check(at_source!=m.exists(b) and (at_source or plan is not None))
            p=a if at_source else b
            s=p.lstat()
            m.clean(s)
            check(stat.S_ISREG(s.st_mode) and 0<s.st_size<=limit and s.st_nlink in (0,1) and s.st_ino)
            sig=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink)
            h=locks.enter_context(m.pin(p,'move' if at_source and move else 'read'))
            f=m.facts(h)
            m.handle_policy(f,sig,vol)
            buf=C.create_string_buffer(s.st_size)
            size=m.DWORD()
            m.require(m.read(h,buf,s.st_size,C.byref(size),None))
            check(size.value==s.st_size and m.facts(h)==f)
            entry=[f[0],f[1],f[2],m.sha(buf.raw)]
            if plan is not None:check(entry==plan[i])
            observed.append(entry)
            blobs.append(buf.raw)
            if at_source:todo.append((h,a,b,f))
        check(observed[0][1]!=observed[1][1])
        folders()
        if move:
            check(plan is not None)
            for h,a,b,f in todo:
                check(not m.exists(b) and m.facts(h)==f and a.lstat().st_ino==f[1])
                rename(h,b)
                check(m.facts(h)[:3]==f[:3] and not m.exists(a) and b.lstat().st_ino==f[1])
    if move:
        check(not any(m.exists(src/s) for s in (c.pdfname(ref),ref+'-Handoff.txt')))
        return pair(ref,op,plan)
    return observed,blobs

def prepare(n,ref,op,digest,version=None):
    plan,(pdf,txt)=pair(ref,op)
    prev=m.JOB
    try:
        m.JOB=dict(job_id=ref,pdf_filename=c.pdfname(ref))
        d=core.parse(txt)
        check(m.sha(m.canonical(d))==digest)
        core.verify(d,pdf)
        if version:
            check(m.sha(txt+repr(m.app.scan()).encode())==version)
        return plan,d
    finally:m.JOB=prev

def queue(n,op,plan):
    c.db.execute('INSERT INTO moves VALUES(?,?,?)',(n,op,json.dumps(plan)))

def finish():
    db=c.db
    for n,op,raw in db.execute('SELECT n,op,plan FROM moves').fetchall():
        with db:
            db.execute('BEGIN IMMEDIATE')
            check(db.execute('SELECT op,plan FROM moves WHERE n=?',(n,)).fetchone()==(op,raw))
            ref,flag=db.execute('SELECT ref,cancelled FROM jobs WHERE n=?',(n,)).fetchone()
            check(flag==(0 if op=='Approved' else 1))
            archive=m.BASE/f'JOB-{n}-Approved'
            plan=json.loads(raw)
            if op=='Approved':
                if not m.exists(archive):
                    # Interrupted before publication. No file may have moved.
                    check(pair(ref,op)[0]==plan)
                    db.execute('DELETE FROM moves WHERE n=?',(n,))
                    continue
                core.describe(n,ref,0)
                _,(pdf,txt)=pair(ref,op,plan)
                check(m.readlocal(archive/(c.pdfname(ref)),2000000)==pdf)
                saved=json.loads(m.readlocal(archive/f'JOB-{n}-Record.json',2000000))
                check(m.readlocal(archive/f'JOB-{n}-JD.txt',128000)==saved['handoff']['jd'].encode())
                prev=m.JOB
                try:
                    m.JOB=dict(job_id=ref,pdf_filename=c.pdfname(ref))
                    check(core.parse(txt)==saved['handoff'])
                finally:m.JOB=prev
            else:check(not m.exists(archive))
            pair(ref,op,plan,True)
            if op=='Restore':
                db.execute('UPDATE jobs SET cancelled=0 WHERE n=?',(n,))
                db.execute('DELETE FROM cancelled_cards WHERE n=?',(n,))
            db.execute('DELETE FROM moves WHERE n=?',(n,))

def routes(route,payload):
    folders()
    db=c.db
    if route=='/retrymove':
        check(payload=={})
        queued=db.execute("SELECT ref FROM moves JOIN jobs USING(n) WHERE op='Approved'").fetchone()
        finish()
        if queued and not c.locate(c.root):
            core.resume_saved(queued[0])
        else:
            c.active='';c.job='New job';m.app=m.last=None
        m.token=c.secrets.token_hex(24);c.render()
        return dict(state='Changed')
    if db.execute('SELECT 1 FROM moves').fetchone():
        raise m.Invalid('Routing paused. Resolve the file conflict and retry routing.')
    if route in ('/draftjd','/requeue'):
        check(set(payload)=={'n','stamp'} and type(payload['n'])==int)
        n=payload['n']
        with db:
            db.execute('BEGIN IMMEDIATE')
            ref,digest,stamp=db.execute('SELECT ref,digest,stamp FROM jobs JOIN cancelled_cards USING(n) WHERE n=? AND cancelled=1',(n,)).fetchone()
            check(payload['stamp']==stamp and not m.exists(m.BASE/f'JOB-{n}-Approved'))
            plan,d=prepare(n,ref,'Restore',digest)
            if route=='/draftjd':return dict(jd=d['jd'])
            queue(n,'Restore',plan)
        try:finish()
        except Exception:raise m.Invalid('Restore interrupted. Close Cleanup and retry routing.')
        if c.active==ref:
            c.active='';c.job='New job';m.app=m.last=None
            m.token=c.secrets.token_hex(24);c.render()
            return dict(state='Changed')
        return dict(state='Queued')
    if route not in ('/approve','/cancel') or m.last is not None:
        return core.request(route,payload)
    check(m.app.state=='Pending' and set(payload)=={'version'} and payload['version']==m.app.ver and m.app.ver)
    n=int(c.job[4:])
    check(not m.exists(m.OUT) and db.execute('SELECT n,cancelled FROM jobs WHERE ref=?',(c.active,)).fetchone()==(n,0))
    op='Approved' if route=='/approve' else 'Cleanup'
    try:
        plan,d=prepare(n,c.active,op,m.sha(m.canonical(m.app.preview)),m.app.ver)
    except Exception:
        return dict(state='Failed',job=c.job,received=m.app.received,message='Routing stopped before saving. Check both original files, integrity and destination conflicts. Reload to retry.')
    if op=='Approved':
        with db:queue(n,op,plan)
        try:result=core.request(route,payload)
        except Exception:raise m.Invalid('Local save interrupted. Check the archive and retry routing.')
        if result.get('state')!='Saved':
            if not m.exists(m.OUT):
                with db:db.execute('DELETE FROM moves WHERE n=?',(n,))
            return result
    else:
        with db:
            db.execute('BEGIN IMMEDIATE')
            check(db.execute('UPDATE jobs SET cancelled=1 WHERE n=? AND ref=? AND cancelled=0',(n,c.active)).rowcount==1)
            db.execute('CREATE TABLE IF NOT EXISTS cancelled_cards(n INTEGER PRIMARY KEY,company TEXT,role TEXT,ms INTEGER,digest TEXT,stamp TEXT)')
            db.execute('INSERT INTO cancelled_cards VALUES(?,?,?,?,?,?)',(n,d['company'],d['role'],m.app.received,m.sha(m.canonical(d)),c.secrets.token_hex(16)))
            queue(n,op,plan)
        m.app.note('Cancelled','Cancelled',True)
        result=dict(state='Cancelled',job=c.job,message='Pair moved locally to Cleanup. Drive sync may take time.')
    try:finish()
    except Exception:
        raise m.Invalid('Decision recorded. File routing incomplete. Check Drive and retry routing.')
    return result

original_setup=c.setup
def setup(base):
    original_setup(base)
    c.db.execute('CREATE TABLE IF NOT EXISTS moves(n INTEGER PRIMARY KEY,op TEXT NOT NULL,plan TEXT NOT NULL)')
    c.db.commit()

def configure():
    check(ROOT is not None and set(IDS)=={"","Approved","Cleanup"})
    c.root=m.WINROOT=ROOT
    core.configure()
    c.setup=setup
    c.request=routes

