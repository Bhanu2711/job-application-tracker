"""Windows integration test. Only temporary fictional data and loopback HTTP."""
import base64
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from contextlib import contextmanager

SOURCE = Path(__file__).resolve().parent
RUNTIME = ['launch.py', 'Integrated.py', 'Recurring.py', 'Candidate.py', 'Routing.py',
           'fixtures.py', 'Start Tracker.cmd', 'Offline Demo.cmd', 'Tracker.ico']


@contextmanager
def server(code, home):
    env = dict(os.environ, LOCALAPPDATA=str(home), TRACKER_TEST='1')
    cmd = ['cmd.exe', '/d', '/c', 'call', 'Start Tracker.cmd', '--demo', '--no-browser']
    proc = subprocess.Popen(cmd, cwd=code, env=env, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        for raw in proc.stdout:
            line = raw.decode(errors='replace').strip()
            if re.fullmatch(r'http://127\.0\.0\.1:[0-9]+', line):
                break
            print(line, flush=True)
        else:
            raise RuntimeError('Launcher did not start')
        port = int(line.split(':')[-1])

        def request(path, payload=None, origin=line):
            conn = http.client.HTTPConnection('127.0.0.1', port, timeout=8)
            try:
                if payload is None:
                    conn.request('GET', '/')
                else:
                    conn.request('POST', '/'+path, json.dumps(payload),
                                 {'Origin': origin, 'X-Intake': token})
                res = conn.getresponse()
                data = res.read()
                if origin != line:
                    assert res.status == 403
                    return
                assert res.status == 200
                if payload is None:
                    return data
                result = json.loads(data)
                assert 'error' not in result, result
                return result
            finally:
                conn.close()

        def post(route, **payload):
            nonlocal token
            html = request('/')
            assert all(x in html for x in (b'id=findJob', b'Offline demo', b'Received', b'Cleanup'))
            token = re.search(rb"'X-Intake':'([a-f0-9]+)'", html)[1].decode()
            return request(route, payload)

        token = ''
        post('records')
        request('records', {}, 'https://example.com')
        again = subprocess.run(cmd, cwd=code, env=env, input=b'', capture_output=True, timeout=8)
        assert again.returncode and b'Already running' in again.stdout+again.stderr, (again.returncode,again.stdout,again.stderr)
        yield post
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)


def pending(post):
    for _ in range(16):
        r = post('state')
        if r['state'] != 'Watching':
            assert r['state'] == 'Pending', r
            return r
        time.sleep(.25)
    raise AssertionError('No Pending record')


def test(home):
    code = home/'Fresh copy with spaces'
    code.mkdir()
    for name in RUNTIME:
        shutil.copyfile(SOURCE/name, code/name)
    env = dict(os.environ, LOCALAPPDATA=str(home), TRACKER_TEST='1')
    cmd = ['cmd.exe','/d','/c','call','Start Tracker.cmd','--no-browser']
    denied = subprocess.run(cmd,cwd=code,env=env,input=b'not-a-valid-inbox\n',
                            capture_output=True,timeout=10)
    assert denied.returncode and b'Stopped safely' in denied.stdout
    assert not (home/'JobTrackerRunnable'/'Private'/'folders.json').exists()
    print('PASS unconfigured private launcher rejects invalid input')
    state = home/'JobTrackerRunnable'/'Demo'
    inbox = state/'Fictional Inbox'
    with server(code, home) as post:
        first = pending(post)
        assert first['job']=='JOB-1' and first['received']>0
        pdf = inbox/first['receivedName']
        handoff = next(inbox.glob('Atlas*-Handoff.txt'))
        original = pdf.read_bytes()
        raw = handoff.read_bytes()
        jd = json.loads(raw)['jd']
        assert first['jd']==jd
        damaged = original.replace(b'FICTIONAL', b'INCORRECT')
        assert damaged != original and len(damaged) == len(original)
        pdf.write_bytes(damaged)
        assert post('approve', version=first['version'])['state']=='Failed'
        assert not post('records')['items']
        pdf.write_bytes(original)
    with server(code, home) as post:
        refreshed = pending(post)
        assert refreshed['received']==first['received']
        first = refreshed
        collision = inbox/'Approved'/pdf.name
        collision.write_bytes(b'occupied')
        assert post('approve', version=first['version'])['state']=='Failed'
        assert collision.read_bytes()==b'occupied' and not post('records')['items']
        collision.rename(home/'collision')
        saved = post('approve', version=first['version'])
        assert saved['state']=='Saved' and saved['received']==first['received'], saved
        archive = state/'Records'/'JOB-1-Approved'
        assert (archive/pdf.name).read_bytes()==original
        assert (archive/'JOB-1-JD.txt').read_bytes()==jd.encode()
        assert (inbox/'Approved'/pdf.name).read_bytes()==original
        assert (inbox/'Approved'/handoff.name).read_bytes()==raw
        assert not pdf.exists() and not handoff.exists()
        assert base64.b64decode(post('pdf',rev=0,id=0)['pdf'])==original
        fields = dict(company=first['company'],role=first['role'],posting='',portal='https://example.com/careers')
        assert post('save',rev=0,action='detach',**fields)['active'] is None
        assert post('save',rev=1,action='undo')['active']==0
        assert post('state')['portal']==fields['portal']
        assert (archive/pdf.name).read_bytes()==original
        print('PASS changed bytes blocked, stable receipt, detach, undo and optional portal')
        print('PASS first job, collision, exact PDF/JD, download and Approved')
        assert post('next')['state']=='Changed'
        second = pending(post)
        assert second['job']=='JOB-2' and not second['posting'] and not second['portal']
        assert post('cancel',version=second['version'])['state']=='Cancelled'
        assert len(list((inbox/'Cleanup').iterdir()))==2 and not (state/'Records'/'JOB-2-Approved').exists()
        draft, = post('cleanup')['items']
        assert post('draftjd',n=draft['n'],stamp=draft['stamp'])['jd']==second['jd']
        assert post('requeue',n=draft['n'],stamp=draft['stamp'])['state']=='Changed'
        restored=pending(post)
        assert restored['job']==second['job'] and restored['received']==second['received']
        assert post('cancel',version=restored['version'])['state']=='Cancelled'
    with server(code,home) as post:
        assert post('state')['state']=='Saved'
        (inbox/pdf.name).write_bytes(original)
        (inbox/handoff.name).write_bytes(raw)
        assert post('next')['state']=='Idle'
        item, = post('records')['items']
        key = dict(n=item['n'],stamp=item['stamp'])
        assert post('trash',**key)['state']=='Changed'
        assert post('records')['items'][0]['trash']
        post('restore',**key)
        assert not post('records')['items'][0]['trash']
        assert (archive/pdf.name).read_bytes()==original
        print('PASS blank URLs, Cancel, Cleanup, restart, Trash, restore and single instance')
        post('trash',**key)
        assert post('purge',**key,confirm='JOB-1')['state']=='Purged'
        assert not archive.exists() and not post('records')['items']
        assert (inbox/'Approved'/pdf.name).read_bytes()==original
        assert post('state')['state']=='Watching'
        print('PASS requeue, duplicate suppression and fictional purge with retained source')
    assert set(p.name for p in code.iterdir())==set(RUNTIME)
    assert not (state.parent/'Private'/'Records').exists()
    (inbox/'Cleanup').rename(home/'previous-cleanup')
    (inbox/'Cleanup').mkdir()
    denied = subprocess.run(cmd+['--demo'],cwd=code,env=env,input=b'',
                            capture_output=True,timeout=10)
    assert denied.returncode and b'Stopped safely' in denied.stdout
    print('PASS replaced folder identity rejected')
    if shutil.which('node'):
        ui = (code/'Integrated.py').read_text(encoding='utf8')
        functions = ui[ui.index('function indiaTime'):ui.index('function renderCards')]
        checks = """
const rows=[{n:11,company:'Cloudberry',role:'Atlas Editor',received: Date.UTC(2025,0,1,20)}];
for(const q of ['JOB-11','berry','EDITOR','02/01/2025','2 Jan 2025','2025-01-02','1:30 AM','']){
 if(filtered(rows,q).length!==1) throw Error(q)
}
if(filtered(rows,'2025-01-01').length || filtered(rows,'missing').length) throw Error('false match')
"""
        subprocess.run(['node','-'],input=(functions+checks).encode(),check=True,timeout=10)
        print('PASS browser filter functions, including IST day rollover')
    else:
        print('SKIP optional Node search tests')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with tempfile.TemporaryDirectory(prefix='tracker-release-') as tmp:
        test(Path(tmp))
