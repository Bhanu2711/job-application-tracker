"""Local real-format intake. Start through launch.py."""
import sys
sys.dont_write_bytecode=True
import Candidate as c
import json,re
m=c.m
check=m.check
parse_original=m.parse
snapshot_original=m.snapshot
request_original=c.request
attach_original=c.attach


def parse(raw):
    d=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=m.unique)
    check(type(d)==dict)
    if 'careers_url' in d:check(type(d['careers_url'])==str)
    d.setdefault('posting_url','')
    portal=d.pop('careers_url',None)
    result=parse_original(m.canonical(d))
    if portal is not None:
        if portal:m.url(portal)
        result['careers_url']=portal
    return result

# Bounded ReportLab link annotations only. No link is opened.
ANNOT=re.compile(rb'(?m)^([1-9]\d{0,5}) 0 obj\s*<<\s*/A\s*<<\s*/S\s*/URI\s*/Type\s*/Action\s*/URI\s*\(([A-Za-z0-9._~:@/+?&=#-]{1,1024})\)\s*>>\s*/Border\s*\[\s*0\s+0\s+0\s*\]\s*/Rect\s*\[\s*(?:\d{1,4}(?:\.\d{1,8})?\s+){3}\d{1,4}(?:\.\d{1,8})?\s*\]\s*/Subtype\s*/Link\s*/Type\s*/Annot\s*>>\s*endobj\b')
def validate_annotations(data,lines):
    links=list(ANNOT.finditer(data))
    check(1<=len(links)<=64 and 1<=data.count(b'/Annots')<=64)
    refs=re.findall(rb'/Annots\s*\[([0-9R\s]+)\]',data)
    check(len(refs)==data.count(b'/Annots') and b' '.join(refs).split()==[token for a in links for token in (a[1],b'0',b'R')])
    # Each array must belong to a page dictionary. No extra actions or orphan references.
    for entry in re.finditer(rb'/Annots\s*\[',data):
        start=data.rfind(b' obj',0,entry.start())
        end=data.find(b'endobj',entry.start())
        check(0<start<entry.start()<end and end-start<=65536)
        page=data[start:end]
        check(re.search(rb'/Type\s*/Page\b',page) and b'stream' not in page and page.count(b'/Annots')==1)
    seen=set()
    for a in links:
        check(int(a[1])+2<len(lines) and a[1] not in seen)
        seen.add(a[1])
        check(len(re.findall(rb'(?<!\d)'+a[1]+rb'\s+0\s+R\b',data))==1)
        check(lines[int(a[1])+2].split()==[b'%010d'%a.start(),b'00000',b'n'])
        target=a[2].decode('ascii')
        check('%' not in target)
        if target.startswith('mailto:'):
            check(re.fullmatch(r'mailto:[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}',target))
            m.url('https://'+target.split('@')[1])
            check('..' not in target and not target.startswith('mailto:.') and '.@' not in target)
        else:
            check(target.startswith('https://'))
            m.url(target)
    return links

def verify(meta,data):
    check(500<=len(data)<=2000000 and len(data)==meta['pdf_bytes'] and m.sha(data)==meta['pdf_sha256'])
    # Static PDFs with a conventional cross-reference table. Never execute or preview the file.
    check(re.match(rb'%PDF-(?:1\.[0-7]|2\.0)[\r\n]',data))
    end=re.search(rb'startxref\s+([0-9]{1,7})\s+%%EOF\s*\Z',data)
    check(end and data.count(b'%%EOF')==1)
    pos=int(end[1])
    check(0<pos<end.start() and data[pos:pos+4]==b'xref')
    table,sep,trailer=data[pos:end.start()].partition(b'trailer')
    check(sep and re.search(rb'/Root\s+\d+\s+\d+\s+R\b',trailer))
    lines=table.splitlines()
    check(lines[0].strip()==b'xref' and len(lines)>3)
    first,count=map(int,lines[1].split())
    check(first==0 and 3<=count<=20000 and len(lines)==count+2)
    for i,line in enumerate(lines[2:]):
        row=re.fullmatch(rb'(\d{10}) (\d{5}) ([nf]) *',line)
        check(row)
        if row[3]==b'n':
            offset=int(row[1])
            check(0<offset<pos and re.match(rb'%d\s+%d\s+obj\b'%(i,int(row[2])),data[offset:offset+48]))
    check(re.search(rb'/Type\s*/Catalog\b',data) and re.search(rb'/Type\s*/Page\b',data))
    scan=data
    if b'/Annots' in data:
        # Validate each complete annotation and apply the default policy to all remaining bytes.
        links=validate_annotations(data,lines)
        for a in reversed(links):scan=scan[:a.start()]+b' '+scan[a.end():]
    names=re.sub(rb'#([a-fA-F0-9]{2})',lambda x:bytes.fromhex(x[1].decode()),scan)
    check(not re.search(rb'/(?:JS|JavaScript|Launch|OpenAction|AA|EmbeddedFiles?|Filespec|RichMedia|AcroForm|XFA|SubmitForm|ImportData|GoToR|GoToE|Encrypt|ObjStm|XRefStm|Prev|Movie|Sound|Rendition|URI|Link|Action|FileAttachment)\b',names,re.I))

def snapshot():
    rows,files,chain,jd=snapshot_original()
    rows[0]['portal']=m.restore().get('careers_url','')
    return rows,files,chain,jd

def attach(ref):
    check(re.fullmatch(c.pattern,ref))
    if folder_id is not None:
        check(m.directory(c.root)==folder_id)
        n=c.number(ref)
        check(not m.exists(m.BASE/f'JOB-{n}-Approved'))
    attach_original(ref)
    if m.last is not None:check(m.restore()['job_id']==ref)

# The single-threaded loopback server serializes archive validation and requests.
# 0 active, 1 cancelled before save, 2 in local Trash. No file is moved.
def applied(n):
    if not c.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='applied_ist'").fetchone():return None
    row=c.db.execute('SELECT value FROM applied_ist WHERE n=?',(n,)).fetchone()
    return row[0] if row else None

def card(payload):
    from datetime import datetime,timezone,timedelta
    check(set(payload)=={'n','stamp','op','args'})
    n,stamp,op,args=(payload[k] for k in ('n','stamp','op','args'))
    check(type(n)==int and 0<n<2**63 and op in ('state','pdf','save') and type(args)==dict)
    check(m.directory(m.BASE)==m.rootid)
    with c.db:
        c.db.execute('BEGIN IMMEDIATE')
        ref,=c.db.execute('SELECT ref FROM jobs WHERE n=? AND cancelled=0',(n,)).fetchone()
        result=describe(n,ref,0,(stamp,op,args))
        if op=='save' and ref==c.active:m.last=result['stamp']
        return result

def describe(n,ref,flag,action=None):
    check(type(n) is int and n>0 and re.fullmatch(c.pattern,ref) and flag in (0,2))
    saved_m=vars(m).copy()
    prior=c.job
    try:
        c.job=f'JOB-{n}'
        m.OUT=m.BASE/(c.job+'-Approved')
        m.SIDE=m.BASE/(c.job+'-Local-Edits-v1')
        m.PDF=m.COPY=c.pdfname(ref)
        m.JOB=dict(job_id=ref,pdf_filename=m.PDF)
        m.NOTE=c.job+'-JD.txt'
        m.META=c.job+'-Record.json'
        m.valid=verify
        m.bind()
        rows,_,chain,_=m.snapshot()
        row=rows[-1]
        check(chain==m.last)
        if action:
            stamp,op,args=action
            check(stamp==chain and flag==0)
            result=c.baseline('/'+op,args)
            if op=='pdf':
                if args['id']:result['name']=result['name'].replace('JOB-PLACEHOLDER',c.job)
            else:result.update(n=n,job=c.job,stamp=m.last)
            return result
        return dict(n=n,received=m.received,company=row['company'],role=row['role'],trash=flag==2,stamp=chain)
    finally:
        c.job=prior
        for k in set(vars(m))-saved_m.keys():delattr(m,k)
        vars(m).update(saved_m)

def purge_local(n,ref,expected):
    # Only called under BEGIN IMMEDIATE for a confirmed, already trashed record.
    check(m.os.name=='nt' and m.BASE==c.base and m.directory(c.base)==m.rootid)
    check(c.base not in c.root.parents and c.root not in c.base.parents and c.root!=c.base)
    name=f'JOB-{n}'
    original=c.base/(name+'-Approved')
    side=c.base/(name+'-Local-Edits-v1')
    C=m.C
    dispose=m.api('SetFileInformationByHandle',m.HANDLE,m.DWORD,m.HANDLE,m.DWORD)
    dirs=[]
    files=[]
    with m.ExitStack() as stack:
        volume=m.directory_pin(stack,c.base)
        def lock(p,isdir):
            check(p.is_relative_to(c.base) and p.resolve(strict=True)==p and p!=c.base)
            ident=m.directory(p) if isdir else m.signature(p)
            h=m.create(str(p),0x10000|0x80,3 if isdir else 1,None,3,0x00200000|(0x02000000 if isdir else 0),None)
            m.require(h!=m.HANDLE(-1).value)
            entry=[h,p]
            stack.callback(lambda: m.close(entry[0]) if entry[0] else None)
            f=m.facts(h)
            check(f[0]==volume and f[1] and f[1]==ident[1] and not f[4]&(1024|1))
            check(bool(f[4]&16)==isdir)
            if not isdir:check(f[3]==1 and f[2]==ident[2])
            (dirs if isdir else files).append(entry)
        def contents(p,names):
            lock(p,True)
            check({x.name for x in p.iterdir()}==names)
        names={name+'-Record.json',name+'-JD.txt',c.pdfname(ref)}
        contents(original,names)
        if m.exists(side):
            count=sum(1 for _ in side.iterdir())
            check(1<=count<=250)
            contents(side,{f'v{i:04d}' for i in range(1,count+1)})
            for i in range(1,count+1):
                sub=side/f'v{i:04d}'
                contents(sub,{'edit.json','replacement.pdf'} if m.exists(sub/'replacement.pdf') else {'edit.json'})
        # Verify bytes and edit chain again before acquiring exclusive file handles.
        check(describe(n,ref,2)==expected)
        for _,p in dirs:
            if p==side:continue
            for filename in (names if p==original else ('edit.json','replacement.pdf')):
                if filename=='replacement.pdf' and not m.exists(p/filename):continue
                lock(p/filename,False)
        check(m.directory(c.base)==m.rootid)
        flag=m.DWORD(1)
        for entry in files+dirs[::-1]:
            h,p=entry
            check(p.is_relative_to(c.base) and p.resolve(strict=True)==p)
            m.require(dispose(h,4,C.byref(flag),C.sizeof(flag)))
            m.require(m.close(h))
            entry[0]=None
            check(not m.exists(p))
    check(not m.exists(original) and not m.exists(side))

def library(route,payload):
    check(m.directory(m.BASE)==m.rootid)
    if route=='/records':
        check(payload=={})
        items=[]
        for n,ref,flag in c.db.execute('SELECT n,ref,cancelled FROM jobs WHERE cancelled IN (0,2) ORDER BY n DESC'):
            if m.exists(m.BASE/f'JOB-{n}-Approved'):
                items.append(describe(n,ref,flag))
        return dict(items=items)
    check(set(payload)==({'n','stamp','confirm'} if route=='/purge' else {'n','stamp'}) and type(payload['n']) is int)
    n=payload['n']
    check(0<n<2**63 and type(payload['stamp']) is str)
    with c.db:
        c.db.execute('BEGIN IMMEDIATE')
        ref,flag=c.db.execute('SELECT ref,cancelled FROM jobs WHERE n=?',(n,)).fetchone()
        check(flag==(2 if route in ('/restore','/purge') else 0))
        item=describe(n,ref,flag)
        check(item['stamp']==payload['stamp'])
        if route=='/purge':
            check(payload['confirm']==f'JOB-{n}' and c.active!=ref)
            if c.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='receipts'").fetchone():
                c.db.execute('DELETE FROM receipts WHERE n=?',(n,))
            if applied(n):c.db.execute('DELETE FROM applied_ist WHERE n=?',(n,))
            purge_local(n,ref,item)
            check(c.db.execute('UPDATE jobs SET cancelled=3 WHERE n=? AND cancelled=2',(n,)).rowcount==1)
            return dict(state='Purged')
        if route=='/open':
            check(not c.active or m.last is not None or c.db.execute('SELECT cancelled FROM jobs WHERE ref=?',(c.active,)).fetchone()==(1,))
        else:
            updated=c.db.execute('UPDATE jobs SET cancelled=? WHERE n=? AND ref=? AND cancelled=?',(2 if flag==0 else 0,n,ref,flag))
            check(updated.rowcount==1)
    if route=='/open':
        resume_saved(ref)
    elif route=='/trash' and ref==c.active:
        c.active=''
        c.job='New job'
        m.last=None
        m.app=None
    else:
        return dict(state='Restored' if flag else 'Trashed')
    m.token=c.secrets.token_hex(24)
    c.render()
    return dict(state='Changed')

def cleanup(route,payload):
    check(m.directory(m.BASE)==m.rootid)
    db=c.db
    if route=='/cleanup':
        check(payload=={})
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='cancelled_cards' AND type='table'").fetchone():
            return dict(items=[])
        rows=db.execute("SELECT n,ref,company,role,ms,stamp FROM cancelled_cards JOIN jobs USING(n) WHERE cancelled=1 ORDER BY ms DESC,n DESC")
        return dict(items=[dict(n=n,company=co,role=role,received=ms,stamp=stamp,filename=c.pdfname(ref)) for n,ref,co,role,ms,stamp in rows])
    n=payload.get('n')
    check(type(n)==int and 0<n<2**63 and set(payload)==({'n','stamp','confirm'} if route=='/forget' else {'n','stamp'}))
    with db:
        db.execute('BEGIN IMMEDIATE')
        ref,digest,stamp=db.execute('SELECT ref,digest,stamp FROM jobs JOIN cancelled_cards USING(n) WHERE n=? AND cancelled=1',(n,)).fetchone()
        check(stamp==payload['stamp'] and re.fullmatch(c.pattern,ref))
        check(not m.exists(m.BASE/f'JOB-{n}-Approved'))
        if route=='/forget':
            check(payload['confirm']==f'JOB-{n}')
            db.execute('DELETE FROM receipts WHERE n=?',(n,))
        else:
            old=m.PDF,m.TXT,m.JOB,m.OUT
            try:
                m.PDF=c.pdfname(ref)
                m.TXT=ref+'-Handoff.txt'
                m.JOB=dict(job_id=ref,pdf_filename=m.PDF)
                m.OUT=m.BASE/f'JOB-{n}-Approved'
                source=m.Intake(c.root)
                check(source.ident==folder_id)
                sig=source.scan()
                data=parse(m.getfile(c.root/m.TXT,sig[m.TXT]))
                check(m.sha(m.canonical(data))==digest and sig[m.PDF][2]==data['pdf_bytes'])
                check(sig==source.scan())
                if route=='/draftjd':return dict(jd=data['jd'])
                check(route=='/requeue')
            except Exception:
                raise m.Invalid('The original pair is missing or changed. The draft stays in Cleanup.')
            finally:
                m.PDF,m.TXT,m.JOB,m.OUT=old
            check(db.execute('UPDATE jobs SET cancelled=0 WHERE n=? AND cancelled=1',(n,)).rowcount==1)
        check(db.execute('DELETE FROM cancelled_cards WHERE n=? AND stamp=?',(n,stamp)).rowcount==1)
    if route=='/forget':return dict(state='Removed')
    if c.active==ref:
        c.active=''
        c.job='New job'
        m.app=m.last=None
        m.token=c.secrets.token_hex(24)
        c.render()
        return dict(state='Changed')
    return dict(state='Queued')

def request(route,payload):
    if route in ('/cleanup','/draftjd','/forget','/requeue'):return cleanup(route,payload)
    if route=='/card':return card(payload)
    if route in ('/records','/purge','/trash','/restore','/open'):
        return library(route,payload)
    if c.active and m.last is not None:
        check(c.db.execute('SELECT cancelled FROM jobs WHERE ref=?',(c.active,)).fetchone()==(0,))
    if route=='/next':
        check(payload=={} and c.active)
        if folder_id is None:return dict(state='Pinned')
        check(m.last is not None or c.db.execute('SELECT cancelled FROM jobs WHERE ref=?',(c.active,)).fetchone()==(1,))
        check(m.directory(c.root)==folder_id)
        ref=c.locate(c.root)
        check(m.directory(c.root)==folder_id)
        if not ref:return dict(state='Idle')
        check(ref!=c.active)
        # The loopback HTTPServer serializes requests. Invalidate stale tabs before allowing edits.
        saved_c=vars(c).copy()
        saved_m=vars(m).copy()
        try:
            m.token=c.secrets.token_hex(24)
            attach(ref)
            check(m.last is None)
        except Exception:
            vars(c).update(saved_c)
            vars(m).update(saved_m)
            raise
        return dict(state='Changed')

    if not c.active:
        check(route=='/state' and payload=={})
        check(m.directory(c.root)==folder_id)
    if c.active and m.last is None:
        check(m.directory(c.root)==folder_id)
        if route in ('/approve','/cancel'):
            check(not m.exists(m.OUT))
            check(m.app.ver and payload.get('version')==m.app.ver)
            check(not c.db.execute('SELECT cancelled FROM jobs WHERE ref=?',(c.active,)).fetchone()[0])
    if route in ('/approve','/cancel') and m.last is None:
        c.db.execute('BEGIN IMMEDIATE')
        try:
            check(not m.exists(m.OUT) and not c.db.execute('SELECT cancelled FROM jobs WHERE ref=?',(c.active,)).fetchone()[0])
            if route=='/cancel':
                check(set(payload)=={'version'} and m.app.state=='Pending')
                n=int(c.job[4:])
                d=m.app.preview
                c.db.execute('CREATE TABLE IF NOT EXISTS cancelled_cards(n INTEGER PRIMARY KEY,company TEXT,role TEXT,ms INTEGER,digest TEXT,stamp TEXT)')
                c.db.execute('INSERT INTO cancelled_cards VALUES(?,?,?,?,?,?)',(n,d['company'],d['role'],m.app.received,m.sha(m.canonical(d)),c.secrets.token_hex(16)))
                check(c.db.execute('UPDATE jobs SET cancelled=1 WHERE n=? AND ref=? AND cancelled=0',(n,c.active)).rowcount==1)
                result=dict(state='Cancelled',job=c.job,message='Moved to Cleanup. Original files remain in Drive.')
            else:
                result=request_original(route,payload)
            c.db.commit()
            if route=='/cancel':m.app.note('Cancelled',result['message'],True)
        except Exception:
            c.db.rollback()
            raise
    else:
        result=None
    try:
        if result is None:result=request_original(route,payload)
    except m.Invalid as exc:
        if 'marked' in str(exc):raise m.Invalid('Use a static PDF up to 2 MB with supported HTTPS or email links only.')
        raise
    state=result.get('state')
    if state=='Pending':result['portal']=m.app.preview.get('careers_url','')
    if state=='Watching':result['message']='Waiting for a matching PDF and job description in Job Application Tracker.'
    if state=='Failed':result['message']=result['message'].replace('test markers','PDF structure').replace('test folder','intake folder')
    if state=='Saved':
        result.update(n=int(c.job[4:]),stamp=m.last)
    if state=='Pending':
        # Only a matched pair gets a receipt. Never derive it from file mtimes.
        n=int(c.job[4:])
        with c.db:
            c.db.execute('CREATE TABLE IF NOT EXISTS receipts(n INTEGER PRIMARY KEY,ms INTEGER NOT NULL)')
            c.db.execute('INSERT OR IGNORE INTO receipts VALUES(?,?)',(n,result['received']))
            ms,=c.db.execute('SELECT ms FROM receipts WHERE n=?',(n,)).fetchone()
            check(type(ms)==int and ms>0)
            result['received']=m.app.received=ms
    elif state=='Failed' and c.active and getattr(m.app,'received',None):
        result['received']=m.app.received
    return result

def resume_saved(ref):
    check(re.fullmatch(c.pattern,ref))
    row=c.db.execute('SELECT n FROM jobs WHERE ref=? AND cancelled=0',(ref,)).fetchone()
    check(row and m.exists(m.BASE/f'JOB-{row[0]}-Approved'))
    attach_original(ref)
    check(m.last is not None and m.restore()['job_id']==ref)

def configure():
    global folder_id
    check(c.root==m.Path(m.WINROOT))
    folder_id=None if '--job' in sys.argv or any(a.startswith('--job=') for a in sys.argv) else m.directory(c.root)
    m.valid=verify
    m.parse=parse
    c.verify=verify
    m.snapshot=snapshot
    c.request=request
    c.attach=attach
    c.resume_saved=resume_saved
    s=m.PAGE
    s=re.sub(r'(<header>.*?<small>).*?</small>',r'\1Local tracker</small>',s)
    s=re.sub(r'(<aside>.*?<small>).*?</small>',r'\1JOB-PLACEHOLDER | Job Application Tracker</small>',s)
    s=re.sub(r'Waiting for the sample .*?</p>','Waiting for the PDF and job description.</p>',s)
    s=re.sub(r'Use only a marked .*?2 MB\.','Static PDF up to 2 MB, with supported HTTPS or email links only.',s)
    s=s.replace('Choose a JOB-PLACEHOLDER test PDF','Choose a static PDF')
    s=s.replace("$('edit').hidden=$('sample').hidden=pending","$('edit').hidden=pending;$('sample').hidden=true")
    s=s.replace('Review the job description before approving. No application will be submitted.','Review the JD and confirm the source. Sender unverified. Approve checks the PDF and saves locally.')
    s=s.replace('R\ufffdsum\ufffd','R\u00e9sum\u00e9').replace('\ufffd','|')
    m.PAGE=s.replace('Sender unverified.', 'Sender unverified. Review PDF links before using them.')

