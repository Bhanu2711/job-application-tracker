# Windows setup

## 1. Extract and check

Use the reviewed runnable ZIP and compare its SHA-256 with the checksum supplied separately by the publisher. In PowerShell run `Get-FileHash -Algorithm SHA256 'path-to-zip'` with your local file path. Right-click the ZIP, choose **Extract All**, and open the folder containing **Start Tracker.cmd**. Keep source on the system disk, outside the Drive inbox. No installation of the Tracker itself, administrator privileges, API keys, npm or pip dependencies are required.

The tested combination is Windows 11, Python 3.13 and a modern browser. Check `python --version` in a new terminal. If necessary obtain Python from [Python for Windows](https://www.python.org/downloads/windows/) and enable the python command. Do not disable security warnings to run untrusted files.

## 2. Verify locally first

Run **Offline Demo.cmd**. Look for the Offline demo label. Approve Atlas Editor and compare **Download PDF** and **View JD** with the fictional record. Cancel Map Designer. Restore that pair from Cleanup if you want to try again. The demo keeps its own local inbox and records. Stop via Ctrl+C before switching modes. Running **Offline Demo.cmd** again resumes the same demo. For a fresh disposable test run `python -B test_release.py`.

## 3. Prepare your own inbox

Only do this if you want provider integration. Use a private computer, an existing account and available free storage. Stop if any provider requires billing, a trial, a card or more access than you intend. There is no paid fallback.

1. Use [Google Drive for desktop](https://support.google.com/drive/answer/10838124) on Windows in **Stream files** mode. Mount it as its own drive letter. Confirm the correct account in Drive. A mirrored folder or ordinary local folder lacks the required Drive identity checks.
2. In your own My Drive create a NEW private folder with a unique name. Do not share it. Create exactly two empty direct child folders named **Approved** and **Cleanup**. Do not use a Drive root, shortcut, shared folder or another Tracker installation's inbox.
3. Wait for Drive to finish syncing. In File Explorer open the parent, click the address bar and copy its complete local path. It must be on a different drive letter from the source and local data. Keep the path stable.
4. Run **Start Tracker.cmd**. Paste that path at the prompt. Check the displayed destination before typing **CONNECT**. The app reads folder IDs from Drive's local filesystem metadata. It refuses missing, duplicate or changed identities and unsupported mounts. The IDs are stored privately outside the repository.
5. Check the displayed parent ID against the last part of your own Drive folder URL. If different, stop. Never post that ID or a screenshot of the console. No public link or sharing change is needed.
6. Follow [Claude setup](CLAUDE_SETUP.md). Start with a fictional job. Check that one Pending card appears and that both files move to the expected subfolder after your decision. Confirm Drive finished syncing online before relying on it.

## 4. Everyday use

Keep Drive running, the launch window open and the page loaded. Use the console's current loopback address if the browser does not open. A second launch refuses to start a second watcher. After a restart use the newly printed address. Clear search to see all cards. Review one Pending pair at a time. If a destination is occupied, stop and investigate. Never overwrite to force a move.

## Private storage and backups

Open `%LOCALAPPDATA%\JobTrackerRunnable` on your own machine. **Demo** and **Private** have separate settings, locks and Records directories. Records contains the SQLite index, numbered approved folders and local edit history. A folder named Fictional Inbox exists only in Demo. The live pair files remain in your own Drive. No account or Drive connection is created by Tracker.

Stop Tracker before backing up the entire Private directory to a protected offline location. Preserve the Drive folder identities and both routed folders. Restore the whole consistent backup rather than combining databases and PDFs from different runs. Never commit, email or publish a backup. Moving to a new account or changing inbox identity is not an automated migration. Do not delete settings to bypass verification.
