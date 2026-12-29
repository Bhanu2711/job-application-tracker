# Job Application Tracker

**Windows · Local web app · Python standard library · Human approval**

## Problem Statement

Job seekers often apply to multiple companies and roles using different versions of their résumés. When an assessment or interview invitation arrives, it can be difficult to remember which job description, application link, and exact résumé were used. Manually organizing these files is time-consuming, and older résumé versions can easily be overwritten or lost.

## Why we built this solution

Job Application Tracker connects an existing Claude résumé-tailoring workflow with Google Drive and a local web app. It automatically matches incoming résumés with their job details, lets the user approve or cancel each entry, and preserves approved records in one searchable place. It keeps application materials organized while leaving actual job submissions entirely under the user's control.

## Step-by-step setup video

[Watch the Job Application Tracker setup tutorial on YouTube](https://youtu.be/Aow46VKXNBY) for the complete Windows setup walkthrough.

## Try it offline in three steps

1. Download the runnable ZIP from the reviewed release, or use **Code → Download ZIP** on the repository. Extract all files to a writable local folder. Do not run inside the ZIP.
2. On Windows 11, check your Python version with `python --version` (3.13 recommended) and that a default browser is available. No pip packages or cloud accounts are needed for the demo.
3. Double-click **Offline Demo.cmd**. Keep the console open. In the browser choose **View JD**, then **Approve** for Atlas Editor. Allow a few seconds for the Map Designer card and choose **Cancel**. Search for Atlas, download the original PDF and open **Cleanup** to find the cancelled draft.

The two fictional records persist between demo sessions. Press Ctrl+C in the console to stop. For private use, read [Setup](SETUP.md) before opening **Start Tracker.cmd**.

## Review each match

![Fictional Atlas Editor record awaiting approval with the posting, JD and PDF filename](pending.png)

The inbox accepts one PDF and a matching text handoff per job. While the page is open, Tracker waits for a stable pair, checks its metadata, assigns a local number and displays one Pending decision at a time. Pending does not guarantee that the PDF passes integrity checks.

| Decision | Local result | Synced inbox result |
|---|---|---|
| Approve | Verify the PDF, save and reopen the exact PDF and full JD | Move the matched pair into Approved after verification |
| Cancel | Keep a Cleanup reference without a Saved record | Move the matched pair into Cleanup |
| Restore from Cleanup | Queue the same job for review | Move the verified pair back to the inbox |
| Delete a saved card | Move it to local Trash, with Restore available | No change |

![Saved fictional job with separate received and saved times and a Download PDF button](saved.png)

## Find and maintain records

- Search by job ID, company, role or Received date in IST. Try a date as DD/MM/YYYY, DD Mon YYYY or YYYY-MM-DD. Received records the first match. Saved records local approval.
- Keep the original posting and a separate optional careers or application-status URL. Links open only when clicked.
- Edit metadata, detach a PDF, add a replacement later or restore an earlier local version. The original approved copy remains available until permanent local deletion.
- Only use **Permanently Delete** inside Trash if you intend to remove the local archive and edits. A reference remains to prevent reimport. There is no built-in undo for that action.

## Boundaries

Tracker organizes materials. It has no employer submission, application-status detection or ATS integration. Saving does not prove which file was submitted. The app runs while the console is open and uses browser polling. There is no hosted backend, device sync or automatic login service.

For live setup, [follow steps 5-7](SETUP.md). Paste one Claude prompt, start Tracker, then replace `PARENT_ID` in the unsent message before sending it once. See [second-laptop results](EVIDENCE.md#second-laptop-check) for the Python 3.10.5 test.

Live intake needs a compatible Windows Drive for desktop streaming mount and an existing Claude connector that can transfer original files. Availability, quotas and per-transfer approval depend on those providers. The app uses no paid API. File checks cannot establish authorship or guarantee PDF safety. See [Security and privacy](SECURITY.md).

## Documentation

[Setup](SETUP.md) · [Claude handoff](CLAUDE_SETUP.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Test and development evidence](EVIDENCE.md) · [Contributing](CONTRIBUTING.md) · [Release notes](CHANGELOG.md)

**Source-available.** You may download and run the unmodified release for personal, noncommercial use or challenge evaluation. See the [copyright and use notice](LICENSE) for restrictions and GitHub rights.
