# Set up Job Application Tracker on Windows

1. **Download the ZIP.** Choose the runnable ZIP from a trusted release.
2. **Extract it.** Right-click the ZIP, choose **Extract All**, then open the extracted folder on your PC. Keep it outside Google Drive.
3. **Check Python.** Open Command Prompt and type `python --version`. If needed, install [Python 3.13 for Windows](https://www.python.org/downloads/windows/). You also need a web browser.
4. **Set up Google Drive for desktop**
   - **Install and sign in.** If needed, [download Drive for desktop from Google](https://www.google.com/drive/download/). Sign in with your own Google account and use **Stream files**.
   - **Check File Explorer.** Open **This PC**. You should see Google Drive with its own drive letter. Open **My Drive**. If it is missing, wait for sync before continuing.
   - **Create the folders.** In My Drive, create a new private folder named **My Tracker**. Inside it, create **Approved** and **Cleanup** yourself. Leave both empty. Tracker checks for these two folders on first launch.
   - **Find the same folder in two places.** Open **My Tracker** in File Explorer for its Windows path (step 6). Open it in Google Drive in your browser and check both folders appear there too. The part after `/folders/` and before any `?` is your folder ID (step 7). Keep it private.
5. **Choose ONE Claude prompt.** In Claude, connect [Google Drive](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors) with the same account as step 4, or check the account if already connected. Copy only the text in the box for your choice. Leave it unsent until step 7.
   - **Already tailoring résumés in Claude?** Use [Prompt A](CLAUDE_SETUP.md#prompt-a) in that same chat. It keeps your existing design and instructions.
   - **Starting from scratch?** Use [Prompt B](CLAUDE_SETUP.md#prompt-b) in a new chat. After the fictional tests, upload your own base résumé once in that chat before your first real job. Keep it out of the Tracker folder.
6. **Start Tracker.** In File Explorer, open **My Tracker** and copy its address. Double-click **Start Tracker.cmd** in the extracted folder. Paste the address, press Enter, check the folder and type `CONNECT`. Press Enter. Keep this window open.
7. **Finish the prompt.** Copy the ID after **Private destination for your Claude prompt only** in the launch window. Check it against the ID in your My Tracker folder's web address. Replace `PARENT_ID` in Claude with that ID and send only your chosen prompt once. Wait for Claude to acknowledge it.
8. **Try a fictional job.** Use the example below. When **Pending** appears, choose **View JD**, then **Approve**. Try a second example and choose **Cancel**. Check the two folders in Drive.

**Just want a preview?** After step 3, double-click **Offline Demo.cmd** instead. It includes two fictional jobs and needs no accounts. Stop it with Ctrl+C in the launch window.

## What each connection does

**Claude's connector** sends the PDF and job details to your Drive. **Drive for desktop** makes those files available on your PC. Tracker watches that local folder. Signing in to Drive for desktop does not connect Claude.

Keep the folder private. Use only your own accounts. If asked, choose **Allow once** only for the intended files and folder. Stop if the destination differs, access is too broad, or a trial, payment or card is required. If your chat cannot transfer files, use the offline demo.

## Two safe examples

Send each example separately. For Prompt B, the fictional applicant in each example serves as the entire base profile for that test. These are real transfers to your own Drive. Do not include your personal information. If the chat tries to use your real resume, stop and use the offline demo instead.

> For this test only, use a fictional applicant called Alex Sample who has practiced editing maps. Do not use any of my personal details. Job description: Cloudberry Paperworks is hiring an Atlas Editor to proofread fictional maps, check place names and document corrections.

Choose **Approve**. Look for **Saved** and **Download PDF**. The PDF and matching handoff should move into **Approved**. Saving does not apply for a job.

> For this test only, use a fictional applicant called Casey Sample who has practiced drawing maps. Do not use any of my personal details. Job description: Pebble Kite Works is hiring a Map Designer to draw fictional routes and review layouts for readability.

Choose **Cancel**. Both files should move into **Cleanup**. You can restore the draft from Tracker's Cleanup view. Check that Drive has finished syncing.

## Next time

Start Drive for desktop, double-click **Start Tracker.cmd** and keep the launch window and browser tab open. In the same chat, send each new posting link or full job description. If Claude cannot read the whole description from the link, paste it. Keep using the same chat without repeating the setup prompt. Provider approval may still be needed. Press Ctrl+C in the launch window to stop Tracker.

## Advanced checks and backups

- **Folder address vs. ID.** Tracker needs the Windows path of the parent folder, copied from File Explorer. Claude needs only the parent ID, the text after `/folders/` and before any question mark in the Drive web address. Never publish the ID, console screenshot or local settings.
- **First launch.** The streamed Drive needs its own drive letter, separate from Windows and the extracted app. The parent must contain only the two empty subfolders. Avoid shortcuts, shared folders and inboxes already in use. Keep the same path and folders after setup.
- **Tested setup.** Windows 11 and Python 3.13. No extra Python packages or API keys are required. If a checksum is supplied, compare it before running the ZIP using `Get-FileHash -Algorithm SHA256 'path-to-zip'` in PowerShell with your actual ZIP path.
- **Private records.** Stop Tracker before backing up the entire `%LOCALAPPDATA%\JobTrackerRunnable\Private` folder to protected storage. Keep both Drive subfolders intact. Demo data is separate. Do not mix backups or delete settings to bypass checks.
- **Need help?** See [Troubleshooting](TROUBLESHOOTING.md) and [Security and privacy](SECURITY.md).
