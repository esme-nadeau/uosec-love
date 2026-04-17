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

You can attempt each level in any order. Giving up on a level reveals the answer and releases your files. Try to figure out each technique before peeking!

---

**1 — Something Looks Off** `All platforms`

<details>
<summary>Reveal technique & solution</summary>

Appends `.locked` to every filename. The files look broken or unreadable, but the actual data is completely untouched — only the name changed.

**Fix:** Rename each file to remove the `.locked` extension.
</details>

---

**2 — Gone Without a Trace** `All platforms`

<details>
<summary>Reveal technique & solution</summary>

Moves all your files into a hidden nested folder buried several directories deep inside the private space folder.

**Fix:** Look for hidden folders (enable "Show hidden files" in your file browser, or run `ls -a` in Terminal). Navigate into `.vault/deep/deeper/hidden/` and move your files back out.
</details>

---

**3 — Lost for Words** `All platforms`

<details>
<summary>Reveal technique & solution</summary>

Overwrites the contents of every file with a fake "FILE ENCRYPTED" message — but saves a backup of each original in a hidden `.backup/` folder before doing so.

**Fix:** Find the hidden `.backup/` folder, then copy each `.bak` file back over its corresponding original (removing the `.bak` extension).
</details>

---

**4 — Hands Off** `macOS / Linux only`

<details>
<summary>Reveal technique & solution</summary>

Strips all read, write, and execute permissions from every file using `chmod 000`. The files are completely intact — the OS simply refuses to let you touch them.

**Fix:** Open Terminal and run `chmod 644 filename` (or `chmod +rw filename`) on each locked file, then try opening them again.
</details>

---

**5 — Now You See Me** `macOS / Linux only`

<details>
<summary>Reveal technique & solution</summary>

Prepends a `.` to every filename. On macOS and Linux, any file starting with a dot is hidden from Finder and standard `ls` output by default.

**Fix:** Run `ls -a` in Terminal to reveal hidden files, then rename each one to remove the leading dot.
</details>

---

**6 — Something Keeps Coming Back** `All platforms`

<details>
<summary>Reveal technique & solution</summary>

A background thread running inside the game re-locks your files every 4 seconds — so any fix you apply gets undone almost immediately.

**Fix:** Close the game entirely first, then rename your files back. Alternatively, if you're fast enough, you can fix the files and click "I fixed them!" before the 4-second timer fires.
</details>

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
