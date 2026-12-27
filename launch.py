"""Windows local-only entry point. Private files always live outside this repository."""
import os
import sys
import json
import re
import webbrowser
from pathlib import Path

import Routing as router
from fixtures import seed

app = router.m
core = router.c
require = app.check
SUBS = ('', 'Approved', 'Cleanup')


def folder_keys(inbox, demo):
    ids, stable = {}, {}
    for sub in SUBS:
        folder = inbox / sub
        identity = app.directory(folder)
        require(identity[1] and folder.is_dir())
        if demo:
            key = list(identity)
        else:
            # Drive for desktop streaming exposes the permanent folder ID via an ADS.
            with open(str(folder) + ':user.drive.id', 'rb') as stream:
                key = stream.read(128).decode('ascii')
            require(re.fullmatch('[A-Za-z0-9_-]{10,100}', key))
        require(app.directory(folder) == identity)
        ids[sub], stable[sub] = identity, key
    require(len(set(ids.values())) == 3 and len({v[0] for v in ids.values()}) == 1)
    require(len({str(v) for v in stable.values()}) == 3)
    return ids, stable


def run():
    import msvcrt
    args = sys.argv[1:]
    require(set(args) <= {'--demo', '--no-browser'})
    demo = '--demo' in args
    sys.argv = sys.argv[:1]
    home = Path(os.environ['LOCALAPPDATA'])
    app.directory(home)
    parent = home / 'JobTrackerRunnable'
    parent.mkdir(exist_ok=True)
    app.directory(parent)
    state = parent / ('Demo' if demo else 'Private')
    state.mkdir(exist_ok=True)
    app.directory(state)
    require(not state.is_relative_to(Path(__file__).resolve().parent))
    lockfile = state / 'session.lock'
    if app.exists(lockfile):
        app.signature(lockfile)
    with lockfile.open('a+b') as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise SystemExit('Already running. Use the address in the original window.')
        config = state / 'folders.json'
        if app.exists(config):
            settings = json.loads(app.readlocal(config, 8192), object_pairs_hook=app.unique)
            inbox = Path(settings['inbox'])
        else:
            require(not app.exists(state / 'Records'))
            if demo:
                inbox = state / 'Fictional Inbox'
                inbox.mkdir()
                for sub in SUBS[1:]:
                    (inbox / sub).mkdir()
                seed(inbox)
            else:
                print('Use a NEW, private, empty Drive folder with empty Approved and Cleanup subfolders.')
                inbox = Path(input('Paste the full Windows path to that folder: ').strip().strip('"'))
        app.directory(inbox)
        require(inbox.resolve(strict=True) == inbox and len(inbox.parts) >= 3)
        if demo:
            require(inbox == state / 'Fictional Inbox')
        else:
            require(inbox.drive != home.drive and inbox.drive != Path(__file__).drive)
            require(not state.is_relative_to(inbox) and not inbox.is_relative_to(parent))
        ids, stable = folder_keys(inbox, demo)
        if app.exists(config):
            require(settings == dict(inbox=str(inbox), keys=stable))
        else:
            if not demo:
                require({p.name for p in inbox.iterdir()} == set(SUBS[1:]))
                require(all(not any((inbox / sub).iterdir()) for sub in SUBS[1:]))
                print('Approve moves matched pairs to Approved. Cancel moves them to Cleanup.')
                print('Inbox:', inbox)
                require(input('Type CONNECT to use only this folder: ') == 'CONNECT')
            with config.open('x', encoding='utf8') as file:
                json.dump(dict(inbox=str(inbox), keys=stable), file)
                file.flush()
                os.fsync(file.fileno())
        if not demo:
            print('Private destination for your Claude prompt only:', stable[''])
        core.base = state / 'Records'
        core.base.mkdir(exist_ok=True)
        app.directory(core.base)
        router.ROOT = inbox
        router.IDS.update(ids)
        router.configure()
        if demo:
            app.PAGE = app.PAGE.replace('Local tracker</small>', 'Offline demo | Fictional data</small>')
        original = core.HTTPServer

        class Server(original):
            def serve_forever(self):
                self.timeout = 10
                if '--no-browser' not in args:
                    webbrowser.open('http://' + app.host + '/')
                else:
                    # The offline runner owns this stdin pipe. EOF stops just this server.
                    import threading
                    def until_eof():
                        sys.stdin.read()
                        self.shutdown()
                    threading.Thread(target=until_eof, daemon=True).start()
                super().serve_forever()

        core.HTTPServer = Server
        print('Keep this console open. Press Ctrl+C here to stop.')
        core.main()


if __name__ == '__main__':
    try:
        run()
    except KeyboardInterrupt:
        pass
    except Exception as error:
        print('Stopped safely. Check the path, folder identities, local files and Drive availability.',
              type(error).__name__)
        sys.exit(1)
