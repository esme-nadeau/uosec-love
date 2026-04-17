define ns = Character("New Student", color="#c09ce5")

image bg scilib = Transform("bg scilib.jpg", xysize=(1920, 1080))

define gui.main_menu_background = Transform("bg scilib.jpg", xysize=(1920, 1080))

init python:
    import os
    import shutil
    import stat
    import platform
    import threading

    _level6_stop_event = None
    _level6_thread = None

    def _reapply_level_6():
        try:
            space = store.private_space_path
            gf = store.game_folder_in_space
            for f in os.listdir(space):
                if f == gf or f.startswith('.') or f.endswith('.locked'):
                    continue
                src = os.path.join(space, f)
                os.rename(src, src + ".locked")
        except Exception:
            pass

    def _level6_loop(stop_event):
        while not stop_event.wait(4):
            _reapply_level_6()

    def apply_level_6():
        global _level6_stop_event, _level6_thread
        space = store.private_space_path
        gf = store.game_folder_in_space
        _stop_level6_thread()
        _strip_locked(space, gf)
        sentinel = os.path.join(space, ".level6_active")
        with open(sentinel, 'w') as f:
            f.write("active")
        _reapply_level_6()
        _level6_stop_event = threading.Event()
        _level6_thread = threading.Thread(target=_level6_loop, args=(_level6_stop_event,), daemon=True)
        _level6_thread.start()

    def check_level_6():
        space = store.private_space_path
        return not any(f.endswith('.locked') for f in os.listdir(space))

    def cleanup_level_6():
        _stop_level6_thread()
        space = store.private_space_path
        for f in list(os.listdir(space)):
            if f.endswith('.locked'):
                src = os.path.join(space, f)
                os.rename(src, src[:-7])
        sentinel = os.path.join(space, ".level6_active")
        if os.path.exists(sentinel):
            os.remove(sentinel)

    def get_user_files():
        space = store.private_space_path
        gf = store.game_folder_in_space
        if not os.path.exists(space):
            return []
        return [f for f in os.listdir(space) if f != gf and not f.startswith('.')]

    def is_unix():
        return platform.system() in ("Darwin", "Linux")

    def _strip_locked(space, gf):
        """Remove any residual .locked extensions before applying a new level."""
        for f in list(os.listdir(space)):
            if f == gf or f.startswith('.'):
                continue
            if f.endswith('.locked'):
                src = os.path.join(space, f)
                try:
                    os.rename(src, src[:-7])
                except Exception:
                    pass

    def _startup_cleanup(space, gf):
        """
        Full cleanup of all possible residual level states.
        Called on startup when we detect we're inside our_private_space,
        before archiving it. Handles the case where the player quit mid-level.
        """
        # Level 6: remove sentinel
        sentinel = os.path.join(space, ".level6_active")
        if os.path.exists(sentinel):
            try:
                os.remove(sentinel)
            except Exception:
                pass

        # Level 1 / 6: strip .locked extensions
        for f in list(os.listdir(space)):
            if f == gf or f.startswith('.'):
                continue
            if f.endswith('.locked'):
                try:
                    os.rename(os.path.join(space, f), os.path.join(space, f[:-7]))
                except Exception:
                    pass

        # Level 4: restore permissions on all files
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            fp = os.path.join(space, f)
            try:
                os.chmod(fp, 0o644)
            except Exception:
                pass

        # Level 5: un-dot hidden files (skip system dots)
        system_dots = {'.DS_Store', '.vault', '.backup', '.level6_active'}
        for f in list(os.listdir(space)):
            if f.startswith('.') and f not in system_dots and f != '.' + gf:
                src = os.path.join(space, f)
                dst = os.path.join(space, f[1:])
                if not os.path.exists(dst):
                    try:
                        os.rename(src, dst)
                    except Exception:
                        pass

        # Level 2: restore files from .vault
        vault_hidden = os.path.join(space, ".vault", "deep", "deeper", "hidden")
        if os.path.exists(vault_hidden):
            for item in os.listdir(vault_hidden):
                src = os.path.join(vault_hidden, item)
                dst = os.path.join(space, item)
                if not os.path.exists(dst):
                    try:
                        shutil.move(src, dst)
                    except Exception:
                        pass
        vault_root = os.path.join(space, ".vault")
        if os.path.exists(vault_root):
            shutil.rmtree(vault_root, ignore_errors=True)

        # Level 3: restore files from .backup
        backup_dir = os.path.join(space, ".backup")
        if os.path.exists(backup_dir):
            for f in list(os.listdir(backup_dir)):
                if f.endswith('.bak'):
                    bak = os.path.join(backup_dir, f)
                    orig = os.path.join(space, f[:-4])
                    try:
                        shutil.copy2(bak, orig)
                    except Exception:
                        pass
            shutil.rmtree(backup_dir, ignore_errors=True)

    def _stop_level6_thread():
        """Ensure the level 6 background thread is stopped."""
        global _level6_stop_event, _level6_thread
        if _level6_stop_event:
            _level6_stop_event.set()
        if _level6_thread:
            _level6_thread.join(timeout=3)
        _level6_stop_event = None
        _level6_thread = None

    # === Level 1: Extension Lock ===

    def apply_level_1():
        space = store.private_space_path
        gf = store.game_folder_in_space
        _stop_level6_thread()
        _strip_locked(space, gf)
        for f in os.listdir(space):
            if f == gf or f.startswith('.') or f.endswith('.locked'):
                continue
            src = os.path.join(space, f)
            os.rename(src, src + ".locked")

    def check_level_1():
        space = store.private_space_path
        return not any(f.endswith('.locked') for f in os.listdir(space))

    def cleanup_level_1():
        space = store.private_space_path
        for f in os.listdir(space):
            if f.endswith('.locked'):
                src = os.path.join(space, f)
                os.rename(src, src[:-7])

    # === Level 2: Hidden Relocation ===

    def apply_level_2():
        space = store.private_space_path
        gf = store.game_folder_in_space
        _stop_level6_thread()
        _strip_locked(space, gf)
        vault = os.path.join(space, ".vault", "deep", "deeper", "hidden")
        os.makedirs(vault, exist_ok=True)
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            shutil.move(os.path.join(space, f), os.path.join(vault, f))

    def check_level_2():
        space = store.private_space_path
        vault_root = os.path.join(space, ".vault")
        if not os.path.exists(vault_root):
            return True
        for root, dirs, files in os.walk(vault_root):
            if files:
                return False
        return True

    def cleanup_level_2():
        space = store.private_space_path
        hidden = os.path.join(space, ".vault", "deep", "deeper", "hidden")
        if os.path.exists(hidden):
            for item in os.listdir(hidden):
                src = os.path.join(hidden, item)
                dst = os.path.join(space, item)
                if not os.path.exists(dst):
                    shutil.move(src, dst)
        vault_root = os.path.join(space, ".vault")
        if os.path.exists(vault_root):
            shutil.rmtree(vault_root, ignore_errors=True)

    # === Level 3: Content Overwrite + Hidden Backup ===

    def apply_level_3():
        space = store.private_space_path
        gf = store.game_folder_in_space
        _stop_level6_thread()
        _strip_locked(space, gf)
        backup_dir = os.path.join(space, ".backup")
        os.makedirs(backup_dir, exist_ok=True)
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            filepath = os.path.join(space, f)
            if os.path.isfile(filepath):
                shutil.copy2(filepath, os.path.join(backup_dir, f + ".bak"))
                with open(filepath, 'wb') as fh:
                    fh.write(b"--- FILE ENCRYPTED ---\n")
                    fh.write(b"Your files have been locked.\n")
                    fh.write(b"Pay the ransom to restore access.\n")

    def check_level_3():
        space = store.private_space_path
        gf = store.game_folder_in_space
        backup_dir = os.path.join(space, ".backup")
        if os.path.exists(backup_dir) and os.listdir(backup_dir):
            return False
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            filepath = os.path.join(space, f)
            if os.path.isfile(filepath):
                try:
                    with open(filepath, 'rb') as fh:
                        if b"FILE ENCRYPTED" in fh.read(50):
                            return False
                except Exception:
                    pass
        return True

    def cleanup_level_3():
        space = store.private_space_path
        backup_dir = os.path.join(space, ".backup")
        if os.path.exists(backup_dir):
            for f in list(os.listdir(backup_dir)):
                if f.endswith('.bak'):
                    bak = os.path.join(backup_dir, f)
                    orig = os.path.join(space, f[:-4])
                    shutil.copy2(bak, orig)
            shutil.rmtree(backup_dir, ignore_errors=True)

    # === Level 4: Permission Lock (macOS/Linux) ===

    def apply_level_4():
        space = store.private_space_path
        gf = store.game_folder_in_space
        _stop_level6_thread()
        _strip_locked(space, gf)
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            os.chmod(os.path.join(space, f), 0o000)

    def check_level_4():
        space = store.private_space_path
        gf = store.game_folder_in_space
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            if not os.access(os.path.join(space, f), os.R_OK | os.W_OK):
                return False
        return True

    def cleanup_level_4():
        space = store.private_space_path
        gf = store.game_folder_in_space
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            try:
                os.chmod(os.path.join(space, f), 0o644)
            except Exception:
                pass

    # === Level 5: Dotfile Disguise (macOS/Linux) ===

    def apply_level_5():
        space = store.private_space_path
        gf = store.game_folder_in_space
        _stop_level6_thread()
        _strip_locked(space, gf)
        for f in os.listdir(space):
            if f == gf or f.startswith('.'):
                continue
            os.rename(os.path.join(space, f), os.path.join(space, "." + f))

    def check_level_5():
        space = store.private_space_path
        gf = store.game_folder_in_space
        visible = [f for f in os.listdir(space) if f != gf and not f.startswith('.')]
        return len(visible) > 0

    def cleanup_level_5():
        space = store.private_space_path
        skip = {'.DS_Store', '.vault', '.backup', '.level6_active'}
        for f in os.listdir(space):
            if f.startswith('.') and f not in skip:
                dst = os.path.join(space, f[1:])
                if not os.path.exists(dst):
                    os.rename(os.path.join(space, f), dst)


screen level_select():

    frame:
        xalign 0.5
        yalign 0.5
        xpadding 60
        ypadding 50
        background "#1a1a2eee"

        vbox:
            spacing 20
            xalign 0.5

            text "LEVEL SELECT" size 38 color "#e94560" xalign 0.5
            text "Can you undo the damage?" size 22 color "#888888" xalign 0.5

            null height 10

            textbutton "1 — Something Looks Off   {size=-4}{color=#888}[[Cross-Platform]{/color}{/size}" action Return(1):
                xalign 0.5
                text_color "#4fc3f7"
                text_hover_color "#ffffff"
                text_size 28

            textbutton "2 — Gone Without a Trace   {size=-4}{color=#888}[[Cross-Platform]{/color}{/size}" action Return(2):
                xalign 0.5
                text_color "#4fc3f7"
                text_hover_color "#ffffff"
                text_size 28

            textbutton "3 — Lost for Words   {size=-4}{color=#888}[[Cross-Platform]{/color}{/size}" action Return(3):
                xalign 0.5
                text_color "#4fc3f7"
                text_hover_color "#ffffff"
                text_size 28

            textbutton "4 — Hands Off   {size=-4}{color=#ff9800}[[macOS / Linux]{/color}{/size}" action Return(4):
                xalign 0.5
                text_color "#4fc3f7"
                text_hover_color "#ffffff"
                text_size 28

            textbutton "5 — Now You See Me   {size=-4}{color=#ff9800}[[macOS / Linux]{/color}{/size}" action Return(5):
                xalign 0.5
                text_color "#4fc3f7"
                text_hover_color "#ffffff"
                text_size 28

            textbutton "6 — Something Keeps Coming Back   {size=-4}{color=#888}[[Cross-Platform]{/color}{/size}" action Return(6):
                xalign 0.5
                text_color "#e94560"
                text_hover_color "#ffffff"
                text_size 28


# ============================================================
#  MAIN STORY
# ============================================================

label start:

    scene bg scilib with fade

    "Another night at the UO Cybersecurity Club."

    "Everyone's slowly filing out, discussing their weekend plans for home labs and Linux optomizations."

    "You hang back, reviewing your notes, when footsteps approach..."

    show student innocentneutral with dissolve

    "Someone from the meeting. They were sitting in the back the whole time."

    show student innocentsmiling

    ns "Hey! Great meeting tonight, huh?"

    show student innocentspeaking

    ns "I'm new around here... Just joined the club this term."

    ns "Hey, I'd love to get to know you better."

    show student innocentsmiling

    ns "I'm going to make a new private folder on your computer. Just for us..."

    show student innocentspeaking

    ns "Hold on one sec..."

    python:
        import os
        import shutil
        import sys

        _stop_level6_thread()

        # Detect whether this is a built distribution (frozen) or dev mode.
        # In built distributions, Ren'Py saves to platform-specific app-data
        # dirs (~/Library/RenPy/ on Mac, %APPDATA%\RenPy\ on Windows), so
        # the path-symlink trick is not needed and should be skipped.
        _is_built = getattr(sys, 'frozen', False)

        # On Mac, config.basedir points INSIDE the .app bundle
        # (e.g. UOSecLove.app/Contents/Resources/autorun).
        # We must walk up the normalized (pre-realpath) path to find the
        # .app boundary, then use os.path.realpath on the .app itself so
        # that any symlink to the .app is resolved for reset-detection.
        _basedir_norm = os.path.normpath(config.basedir)
        game_dir = None
        if platform.system() == "Darwin":
            _p = _basedir_norm
            while True:
                if _p.endswith('.app') and os.path.isdir(_p):
                    game_dir = os.path.realpath(_p)
                    break
                _parent = os.path.dirname(_p)
                if _parent == _p:
                    break
                _p = _parent

        # Non-Mac, or Mac dev mode where no .app is in the path
        if game_dir is None:
            game_dir = os.path.realpath(_basedir_norm)

        parent_dir = os.path.dirname(game_dir)
        game_folder_name = os.path.basename(game_dir)
        enclosing_name = "our_private_space"

        if os.path.basename(parent_dir) == enclosing_name:
            grandparent_dir = os.path.dirname(parent_dir)
            original_path = os.path.join(grandparent_dir, game_folder_name)

            _startup_cleanup(parent_dir, game_folder_name)

            if os.path.islink(original_path):
                os.unlink(original_path)

            try:
                os.rename(game_dir, original_path)
            except OSError:
                shutil.move(game_dir, original_path)

            suffix = renpy.random.randint(10**15, 10**16 - 1)
            renamed = os.path.join(grandparent_dir, "{}_{}".format(enclosing_name, suffix))
            try:
                os.rename(parent_dir, renamed)
            except OSError:
                try:
                    shutil.move(parent_dir, renamed)
                except Exception:
                    pass

            game_dir = original_path
            parent_dir = grandparent_dir

        enclosing_path = os.path.join(parent_dir, enclosing_name)
        new_game_path = os.path.join(enclosing_path, game_folder_name)

        os.makedirs(enclosing_path, exist_ok=True)
        if not os.path.exists(new_game_path):
            moved = False
            try:
                os.rename(game_dir, new_game_path)
                moved = True
            except OSError:
                try:
                    shutil.move(game_dir, new_game_path)
                    moved = True
                except Exception:
                    pass

            # Only create a symlink in dev mode — distributions don't need it
            # because saves go to the platform app-data directory, not a
            # path relative to the game folder.
            if moved and not _is_built and not os.path.exists(game_dir):
                try:
                    os.symlink(new_game_path, game_dir)
                except OSError:
                    pass

        store.private_space_path = enclosing_path
        store.game_folder_in_space = game_folder_name

    show student innocentsmiling

    ns "There! I made a little folder for us."

    ns "Y'know..."

    show student innocentspeaking

    ns "I think the best way to get know someone is... their favorite computer files."

    show student innocentsmiling

    ns "Go ahead, drop your favorite files into our folder. I'll wait right here."

label check_files:

    menu:
        "I've added my files to the folder.":
            pass

    python:
        import os
        items = os.listdir(store.private_space_path)
        user_files = [f for f in items if f != store.game_folder_in_space and not f.startswith('.')]
        store.has_new_files = len(user_files) > 0
        store.file_count = len(user_files)

    if not has_new_files:
        show student sulking

        ns "Hey... I don't see anything new in there."

        ns "Come on, don't be shy! Drop some files into our folder and try again."

        show student innocentsmiling

        ns "I'll be right here waiting."

        jump check_files

    show student innocentsmiling

    ns "Oh! Let me see what you shared..."

    ns "You put [file_count] file(s) in there. That's so sweet of you."

    show student innocentspeaking

    ns "Let me take a closer look."

    show student wickedneutral with dissolve

    "Something shifts behind their eyes..."

    show student wickedspeaking

    ns "You're really trusting, huh? Handing over your files like that."

    show student wickedneutral

    ns "They're mine now. I can do whatever I want with 'em."

    show student wickedspeaking

    ns "Ohhh... You want them back? Alright, on one condition."

    show student wickedneutral

    ns "Go on a date with me!"

    show student wickedspeaking

    ns "Until then, your files aren't going anywhere."

    show student wickedneutral

    ns "Actually... let's make this interesting."

    show student wickedspeaking

    ns "I have a few tricks for keeping your files hostage. And I'll let you pick which one."

    jump level_select


# ============================================================
#  LEVEL SELECT
# ============================================================

label level_select:

    show student wickedneutral

    $ level_choice = renpy.call_screen("level_select")

    if level_choice == 1:
        jump level_1
    elif level_choice == 2:
        jump level_2
    elif level_choice == 3:
        jump level_3
    elif level_choice == 4:
        jump level_4
    elif level_choice == 5:
        jump level_5
    elif level_choice == 6:
        jump level_6


# ============================================================
#  LEVEL 1 — Extension Lock (Cross-Platform)
# ============================================================

label level_1:

    show student wickedspeaking

    ns "Let's start simple."

    $ apply_level_1()

    ns "Go ahead and try to open your files, you won't be able to!"

    show student wickedneutral

    ns "Fix it if you can."

label level_1_check:

    menu:
        "I've fixed it!":
            $ _level_passed = check_level_1()
        "Accept the date and get your files back":
            $ cleanup_level_1()
            show student innocentsmiling
            ns "Alright, I'll let you in on this one."
            show student innocentspeaking
            ns "All I did was append {b}.locked{/b} to the end of every filename."
            ns "The actual file data was never touched. It's the same bytes on disk."
            ns "To beat this, you just rename the files back and remove the .locked extension."
            show student innocentsmiling
            ns "File extensions don't equal encryption. Now, about that date..."
            jump level_select

    if _level_passed:
        $ cleanup_level_1()
        show student sulking
        ns "Fine. Renaming files back works. Extensions don't change the actual data."
        ns "But that was the easy one..."
    else:
        show student wickedspeaking
        ns "Nice try. Your files still have the wrong extensions."
        jump level_1_check

    menu:
        "Return to Level Select":
            jump level_select


# ============================================================
#  LEVEL 2 — Hidden Relocation (Cross-Platform)
# ============================================================

label level_2:

    show student wickedspeaking

    ns "Your files are gone! Deleted."

    $ apply_level_2()

    ns "...or are they?"

    show student wickedneutral

    ns "Find your files... if you can."

label level_2_check:

    menu:
        "I've found and restored them!":
            $ _level_passed = check_level_2()
        "Accept the date and get your files back":
            $ cleanup_level_2()
            show student innocentsmiling
            ns "Let me show you what happened."
            show student innocentspeaking
            ns "I moved all your files into a hidden folder called {b}.vault{/b}, buried several directories deep."
            ns "On macOS and Linux, folders starting with a dot are hidden by default. On any system, you might miss nested directories if you're not looking."
            ns "To beat this, check for hidden folders with {b}ls -a{/b} on Unix, or enable hidden items in your file browser."
            ns "Then navigate into .vault/deep/deeper/hidden/ and move your files back."
            show student innocentsmiling
            ns "Never assume files are deleted just because you can't see them. Now, about that date..."
            jump level_select

    if _level_passed:
        $ cleanup_level_2()
        show student sulking
        ns "You found the vault. Just because you can't see files doesn't mean they're gone."
        ns "Always check the filesystem."
    else:
        show student wickedspeaking
        ns "Still can't find them? They're closer than you think..."
        jump level_2_check

    menu:
        "Return to Level Select":
            jump level_select


# ============================================================
#  LEVEL 3 — Content Overwrite (Cross-Platform)
# ============================================================

label level_3:

    show student wickedspeaking

    ns "This time I didn't just rename them. I {i}overwrote{/i} your files."

    $ apply_level_3()

    ns "Go ahead, open one and see what's left."

    show student wickedneutral

    ns "Your data's been replaced!"

label level_3_check:

    menu:
        "I've restored the originals!":
            $ _level_passed = check_level_3()
        "Accept the date and get your files back":
            $ cleanup_level_3()
            show student innocentsmiling
            ns "Alright, let me explain."
            show student innocentspeaking
            ns "I replaced the contents of every file with a fake \"encrypted\" message. But before that, I saved backups."
            ns "The backups were hidden inside a {b}.backup{/b} folder, a dot-prefixed directory invisible by default."
            ns "Each backup had a {b}.bak{/b} extension. To beat this, you'd find the hidden folder, then restore each .bak over the corrupted original."
            ns "This combines content destruction with hidden relocation. Two techniques in one!!"
            show student innocentsmiling
            ns "Real ransomware doesn't leave backups. That's why you should always keep your own. Now, about that date..."
            jump level_select

    if _level_passed:
        $ cleanup_level_3()
        show student sulking
        ns "You found the hidden backups and restored everything. Impressive."
        ns "A real attacker wouldn't leave backups at all..."
    else:
        show student wickedspeaking
        ns "The originals aren't gone forever. But they're not where you'd expect. Have you checked for anything hidden?"
        jump level_3_check

    menu:
        "Return to Level Select":
            jump level_select


# ============================================================
#  LEVEL 4 — Permission Lock (macOS / Linux)
# ============================================================

label level_4:

    $ _is_unix = is_unix()

    if not _is_unix:
        show student wickedspeaking
        ns "This attack only works on macOS and Linux. Come back on the right system."
        jump level_select

    show student wickedspeaking

    $ apply_level_4()

    ns "Your files are right there. Go ahead, try to open one."

    ns "...you can't, can you?"

    show student wickedneutral

    ns "I revoked your permissions!"

label level_4_check:

    menu:
        "I've restored access!":
            $ _level_passed = check_level_4()
        "Accept the date and get your files back":
            $ cleanup_level_4()
            show student innocentsmiling
            ns "Ok, here's what I did to you."
            show student innocentspeaking
            ns "I ran {b}chmod 000{/b} on every file, which strips all read, write, and execute permissions."
            ns "The files are still there, completely intact, but the operating system refuses to let you touch them."
            ns "To fix it, open a terminal and run {b}chmod +rw{/b} on each file, or {b}chmod 644{/b} to restore normal permissions."
            show student innocentsmiling
            ns "Permissions are the gatekeepers of every Unix system. Now, about that date..."
            jump level_select

    if _level_passed:
        $ cleanup_level_4()
        show student sulking
        ns "Yeah, chmod..."
        ns "Permissions are the gatekeepers of every Unix system."
    else:
        show student wickedspeaking
        ns "Still locked out? Look into how Unix file permissions work."
        jump level_4_check

    menu:
        "Return to Level Select":
            jump level_select


# ============================================================
#  LEVEL 5 — Dotfile Disguise (macOS / Linux)
# ============================================================

label level_5:

    $ _is_unix = is_unix()

    if not _is_unix:
        show student wickedspeaking
        ns "This attack is designed for macOS and Linux. Come back on the right system."
        jump level_select

    show student wickedspeaking

    $ apply_level_5()

    ns "Your files are gone again. But this time I didn't move them anywhere."

    show student wickedneutral

    ns "The folder looks empty, doesn't it?"

label level_5_check:

    menu:
        "I've made them visible again!":
            $ _level_passed = check_level_5()
        "Accept the date and get your files back":
            $ cleanup_level_5()
            show student innocentsmiling
            ns "Ha, this one's a classic Unix trick."
            show student innocentspeaking
            ns "I added a {b}dot{/b} to the beginning of every filename. On macOS and Linux, any file starting with {b}.{/b} is hidden by default."
            ns "Your file manager and {b}ls{/b} won't show them unless you specifically ask."
            ns "To beat this, run {b}ls -a{/b} in the terminal to reveal hidden files, then rename each one to remove the leading dot."
            show student innocentsmiling
            ns "Always check what's really there, not just what's shown. Now, about that date..."
            jump level_select

    if _level_passed:
        $ cleanup_level_5()
        show student sulking
        ns "Dotfiles."
        ns "Remember: {b}ls -a{/b} reveals everything."
    else:
        show student wickedspeaking
        ns "Still can't see them? On Unix, some files hide in plain sight."
        jump level_5_check

    menu:
        "Return to Level Select":
            jump level_select


# ============================================================
#  LEVEL 6 — It's Just a Program (Cross-Platform)
# ============================================================

label level_6:

    show student wickedspeaking

    ns "This one is a little different."

    show student wickedneutral

    ns "I've locked your files. But this time, something is actively fighting to keep them that way."

    show student wickedspeaking

    $ apply_level_6()

    ns "Go ahead. Try to fix them. I'll wait."

    show student wickedneutral

    ns "The clock is ticking."

label level_6_check:

    menu:
        "I fixed them!":
            $ _level_passed = check_level_6()
        "Accept the date and get your files back":
            $ cleanup_level_6()
            show student innocentsmiling
            ns "A date it is! Let me show you what was really going on."
            show student innocentspeaking
            ns "While you were playing, a background thread was running inside the game, re-locking your files every four seconds."
            ns "The only reliable fix is to {b}kill the process first.{/b} Close the game, then fix your files. Or if you're quick, you can fix them while it's running... but good luck beating the clock."
            show student innocentsmiling
            ns "Always terminate the malicious process before attempting recovery. Now, about that date..."
            jump level_select

    if _level_passed:
        $ cleanup_level_6()
        show student sulking
        ns "..."
        ns "You were fast."
        show student wickedneutral
        ns "But you got lucky with the timing window. In a real attack, the process would be harder to outrun."
        ns "The real lesson is to kill the program first, {i}then{/i} clean up."
    else:
        show student wickedspeaking
        ns "See? It came right back."
        ns "Something is actively undoing your work."
        jump level_6_check

    menu:
        "Return to Level Select":
            jump level_select
