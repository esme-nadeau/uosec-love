# UOSec Love

A Ren'Py visual novel made for the **UO Cybersecurity Club** as an interactive demonstration of techniques used in scareware and ransomware attacks. All file changes are safe, controlled, and reversible.

---

## ⚠️ PLEASE READ BEFORE RUNNING

Run the following steps **exactly**:

1. Download the distribution zip for your device (`-mac.zip` or `-pc.zip`)
2. Create a temporary folder on your Desktop
3. Move the zip file into that folder
4. Extract the zip inside the folder
5. Run the program (`UOSecLove.app` on Mac, `UOSecLove.exe` on PC)
6. Grant the program permission to access your files if prompted

> **This is a safe, controlled demonstration** of techniques used in scareware attacks to make files appear irreversibly encrypted. The game is harmless and will reverse all temporary changes to your files at the end of each playthrough.

---

## Gameplay

You are a member of the UO Cybersecurity Club. After a weekly meeting on ransomware, a mysterious new member approaches you and asks you to drop your favourite files into a shared folder — then holds them hostage. Your job is to undo each of their six attack techniques and get your files back.

### Levels

| # | Name | Platform | Technique |
|---|------|----------|-----------|
| 1 | Something Looks Off | All | Appends `.locked` to every filename. Files look broken but data is untouched. Rename them back. |
| 2 | Gone Without a Trace | All | Moves files into a hidden nested folder (`.vault/deep/deeper/hidden/`). Find and move them back. |
| 3 | Lost for Words | All | Overwrites file contents with a fake "encrypted" message. Backups are hidden in a `.backup/` folder — find and restore them. |
| 4 | Hands Off | macOS / Linux | Strips file permissions with `chmod 000`. Files exist but can't be opened. Use `chmod +rw` or `chmod 644` to restore access. |
| 5 | Now You See Me | macOS / Linux | Prepends a `.` to every filename, hiding them from the file browser. Use `ls -a` in Terminal to reveal them, then rename them back. |
| 6 | Something Keeps Coming Back | All | A background thread inside the game re-locks your files every 4 seconds. You must either be fast enough to fix them in the window, or close the game first — then fix them. |

You can attempt each level in any order. Giving up on a level reveals the answer and releases your files.

---

## Mac Troubleshooting

If you see a **"Read-only file system"** translocation error when the game tries to create its private folder, macOS's Gatekeeper is sandboxing the app in a temporary read-only path. Fix it by running this in Terminal (replace the path with where your `.app` actually is):

```bash
xattr -dr com.apple.quarantine /path/to/UOSecLove.app
```

Then relaunch the app. Alternatively, **right-click → Open** and click **Open** in the security dialog.

---

## Safety Notes

- The game only ever touches files inside the `our_private_space` folder it creates
- All level effects are fully reversed when you complete or give up a level
- On restart, any residual state from a previous session is automatically cleaned up
- No admin privileges are required
- No files outside the designated folder are ever modified
