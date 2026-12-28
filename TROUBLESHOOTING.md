# Troubleshooting

| Symptom | What to check |
|---|---|
| Windows cannot find Python | Check `python --version` in a new terminal. Python 3.13 is recommended. A second laptop ran release `a7f0818` on Python 3.10.5. Extract the whole ZIP before running. |
| Already running | Return to the existing console. Copy its current loopback address to your browser. Stop that instance with Ctrl+C before restarting. |
| Where do I paste the Parent ID? | Give the Windows path to **Start Tracker.cmd**. After `CONNECT`, check the printed ID against the My Tracker web address. In the unsent Claude prompt, replace only `PARENT_ID` and send once. See [steps 5-7](SETUP.md). |
| Setup stops safely | Check that the inbox is empty except for Approved and Cleanup, the path is absolute and the streamed Drive has its own drive letter. Folder ID metadata must be available. Never substitute fake IDs. |
| Stale tab or forbidden response | Use the current console URL, reload once, and make decisions in one tab. A restart or change of active record can invalidate the prior page. |
| Nothing arrives | Keep the page open and search clear. Verify the account, exact parent, file extensions, unique filename and reference, and that Drive sync has finished. Pending jobs are presented one at a time. |
| Failed verification | Compare the exact file size and hash with the JSON. Check JD length, company/role substrings, URLs and file format. Ask for a corrected export of the same job. Never disable validation. |
| Routing paused | Stop editing or renaming files. Check for locks, stale sync and collisions. Preserve both originals and destinations. After resolving the conflict, use Retry routing if offered. If identities changed, stop and recover from a verified backup. |
| No PDF attached | A local edit detached the file. Use Edit and restore a previous version or upload a new static PDF. |
| Missing card | Clear search. Check Cleanup for cancelled drafts and Trash for deleted saved jobs. Check whether you opened Demo or Private. |
| Need help | Reproduce with the offline demo. Share only the exact action, sanitized error, OS and Python version. |

## Supported inputs

Use plain UTF-8 JSON up to 1,000,000 bytes, with a nonempty JD up to 128,000 UTF-8 bytes. Company and role are single-line literal excerpts up to 160 and 240 characters. Leave unknowns empty. Use public HTTPS links or blank fields.

Use a static PDF of 500–2,000,000 bytes with a conventional cross-reference table. Encrypted files, active actions, forms, attachments, incremental updates and many modern compressed structures are rejected. Only a narrow ReportLab-style subset of HTTPS and mailto annotations is supported. For the broadest compatibility export without hyperlinks. Do not replace or rename one file in a pair without regenerating matching metadata.

A local move can succeed before cloud sync finishes. If a move is interrupted, preserve the local Records directory and all source files. The routing journal checks identities and bytes before continuing. Do not delete the SQLite database, renumber jobs or merge folders manually.
