import argparse,sqlite3,importlib.util,re,secrets,sys,os
from pathlib import Path
from http.server import HTTPServer
sys.dont_write_bytecode=True
code=Path(__file__).resolve().parent
base=None
spec=importlib.util.spec_from_file_location('approved',code/'Integrated.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
root=None
named_pattern=r'(?!(?i:TrackTest|TrackerTest|JOB-PLACEHOLDER))(?!(?i:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])--)(?![A-Za-z0-9-]*---)[A-Za-z0-9](?:[A-Za-z0-9-]{0,94}[A-Za-z0-9])?--[0-9a-f]{12}'
pattern=named_pattern
def pdfname(ref):
    m.check(re.fullmatch(pattern,ref))
    stem=ref.rsplit('--',1)[0]
    m.check('--' not in stem)
    return stem+'.pdf'
def unique_pair(folder,ref):
    key=pdfname(ref).lower()
    for p in folder.iterdir():
        if p.name.endswith('-Handoff.txt') and re.fullmatch(pattern,p.name[:-12]):
            other=p.name[:-12]
            m.check(other==ref or pdfname(other).lower()!=key)
    for other, in db.execute('SELECT ref FROM jobs'):
        m.check(other==ref or pdfname(other).lower()!=key)
def setup(folder):
    global db
    m.directory(folder)
    p=folder/'numbers.sqlite3'
    if m.exists(p):m.signature(p)
    db=sqlite3.connect(p)
    db.execute('CREATE TABLE IF NOT EXISTS jobs(n INTEGER PRIMARY KEY AUTOINCREMENT,ref TEXT UNIQUE NOT NULL,cancelled INTEGER DEFAULT 0)')
    db.commit()
def number(ref):
    m.check(re.fullmatch(pattern,ref))
    with db:
        db.execute('BEGIN IMMEDIATE')
        row=db.execute('SELECT n FROM jobs WHERE ref=?',(ref,)).fetchone()
        if row:return row[0]
        return db.execute('INSERT INTO jobs(ref) VALUES(?)',(ref,)).lastrowid
def locate(folder):
    ident=m.directory(folder)
    names={x.name for x in folder.iterdir()}
    m.check(ident==m.directory(folder))
    refs=sorted(n[:-12] for n in names if n.endswith('-Handoff.txt') and re.fullmatch(pattern,n[:-12]) and pdfname(n[:-12]) in names)
    for ref in refs:unique_pair(folder,ref)
    # Resume a pending decision before assigning a number to a later pair.
    for n,ref in db.execute('SELECT n,ref FROM jobs WHERE cancelled=0 ORDER BY n DESC'):
        if ref in refs and not m.exists(m.BASE/f'JOB-{n}-Approved'):return ref
    for ref in refs:
        if not db.execute('SELECT 1 FROM jobs WHERE ref=?',(ref,)).fetchone():return ref
    return None
def verify(meta,data):
    raise RuntimeError("Validator not initialized")
def attach(ref):
    global active,job
    n=number(ref)
    job=f'JOB-{n}'
    active=ref
    m.PDF=pdfname(ref)
    m.TXT=ref+'-Handoff.txt'
    m.JOB=dict(job_id=ref,pdf_filename=m.PDF)
    m.OUT=m.BASE/(job+'-Approved')
    m.SIDE=m.BASE/(job+'-Local-Edits-v1')
    m.COPY=m.PDF
    m.NOTE=job+'-JD.txt'
    m.META=job+'-Record.json'
    m.last=None
    m.valid=verify
    if m.exists(m.OUT):m.bind()
    else:
        m.check(not m.exists(m.SIDE))
        m.app=m.Intake(root)
    render()
def render():
    html=m.PAGE.replace('JOB-PLACEHOLDER',job).replace('Saved application','Local intake')
    html=html.replace("if(r.state==='Pending'){","if(r.job && r.job!=="+repr(job)+"){location.reload();stop=true;return} if(r.state==='Pending'){")
    m.page=html.replace('__TOKEN__',m.token).encode()
baseline=m.request
def request(route,payload):
    if not active:
        m.check(route=='/state' and payload=={})
        try:
            ref=locate(root)
            if not ref:return dict(state='Watching',message='Waiting for a new PDF and full job description.')
            attach(ref)
        except Exception:return dict(state='Failed',message='Failed to verify the intake folder or local index. Restart after checking them.')
    result=baseline(route,payload)
    if result.get('state')=='Cancelled':
        with db:db.execute('UPDATE jobs SET cancelled=1 WHERE ref=?',(active,))
    if result.get('state')=='Blocked':result.update(state='Failed',message='Failed verification. '+m.app.events[-1])
    if route=='/pdf':result['name']=result['name'] if result['name']==m.PDF else result['name'].replace('JOB-PLACEHOLDER',job)
    return dict(result,job=job)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--job',type=int)
    args=parser.parse_args()
    m.BASE=base
    m.rootid=m.directory(base)
    setup(base)
    m.token=secrets.token_hex(24)
    m.request=request
    if args.job:
        ref=db.execute('SELECT ref FROM jobs WHERE n=? AND cancelled=0',(args.job,)).fetchone()
        m.check(ref and m.exists(base/f'JOB-{args.job}-Approved'))
        attach(ref[0])
    else:
        # Resume the last saved card when there is no outstanding pair.
        row=db.execute('SELECT n,ref FROM jobs WHERE cancelled=0 ORDER BY n DESC LIMIT 1').fetchone()
        if row and m.exists(base/f'JOB-{row[0]}-Approved') and not locate(root):
            resume_saved(row[1])
        else:render()
    with HTTPServer(('127.0.0.1',0),m.Handler) as server:
        m.host='127.0.0.1:'+str(server.server_port)
        print('http://'+m.host,flush=True)
        server.serve_forever()
job='New job'
active=''
