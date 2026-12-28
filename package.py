"""Package only reviewed Git blobs. Run from the release repository on Windows."""
import hashlib
import io
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = set("""
.gitattributes .gitignore AGENTS.md CHANGELOG.md CLAUDE_SETUP.md CONTRIBUTING.md
Candidate.py Integrated.py README.md Recurring.py Routing.py SECURITY.md SETUP.md
TROUBLESHOOTING.md Tracker.ico fixtures.py launch.py pending.png saved.png
test_release.py EVIDENCE.md package.py LICENSE
""".split()) | {'Start Tracker.cmd', 'Offline Demo.cmd'}
BINARY = {'pending.png','saved.png','Tracker.ico'}
DENY = re.compile(
    rb'(?i)(?:(?<![a-z])[a-z]:[\\/]|/[U]sers/|/[h]ome/|[\w.+-]+@[\w.-]+\.[a-z]{2,}|'
    rb'--[p]rofile-directory|drive\.google\.com/|[a-z0-9_-]{30,}\.(?:apps\.googleusercontent\.com)|'
    rb'-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:ghp_|AIza|sk-proj-)[\w-]{12,}|'
    rb'(?<![a-z0-9])[0-9a-f]{40,}(?![a-z0-9])|(?<!\w)(?<!/articles/)1[\w-]{30,40}(?!\w))')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def check_tree(commit):
    names = set(git('ls-tree','-r','--name-only',commit).decode().splitlines())
    if names - FILES or (commit == 'HEAD' and names != FILES):
        raise ValueError('Unexpected release file list')
    content = {}
    for name in sorted(names):
        data = git('show',commit+':'+name)
        if name not in BINARY:
            text = data.decode('utf8')
            if DENY.search(data) or '\ufffd' in text:
                raise ValueError('Review potentially sensitive content in '+name)
            if name.endswith('.cmd'):
                data = data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
            if name.endswith('.md') and commit=='HEAD':
                for href in re.findall(r'\]\(([^)]+)\)',text):
                    if not href.startswith(('https://','#')) and href.split('#')[0] not in FILES:
                        raise ValueError('Broken link in '+name)
        content[name] = data
    return content


def package():
    if git('status','--porcelain').strip():
        raise ValueError('Review outstanding changes before building')
    commits = git('rev-list','--all').decode().splitlines()
    for commit in commits:
        check_tree(commit)
    content = check_tree('HEAD')
    print('Allowlist and text checks passed for',len(commits),'commits')
    stream = io.BytesIO()
    with zipfile.ZipFile(stream,'w') as archive:
        for name, data in content.items():
            archive.writestr('Job Application Tracker/'+name,data,compress_type=zipfile.ZIP_DEFLATED)
    raw = stream.getvalue()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.testzip() or any(archive.read('Job Application Tracker/'+n)!=v for n,v in content.items()):
            raise ValueError('ZIP verification failed')
    out = ROOT/'dist'
    if out.is_symlink() or out.is_junction() or out.resolve().parent != ROOT:
        raise ValueError('Unexpected output directory')
    out.mkdir(exist_ok=True)
    path = out/('Job-Application-Tracker-'+git('rev-parse','--short','HEAD').decode().strip()+'.zip')
    digest = hashlib.sha256(raw).hexdigest()
    with path.open('xb') as f:
        f.write(raw)
    with path.with_suffix('.sha256').open('x',encoding='ascii') as f:
        f.write(digest+'  '+path.name+'\n')
    print(path.name,len(raw),digest)


if __name__=='__main__':
    package()
