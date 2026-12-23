# Git Command SOP

How to save, share and merge Merry-Merry-Racersz-X. The [Git Cheat Sheet](Git%20Cheat%20Sheet.md) is the short version.

**The GitHub repo is public. Anything you push, anyone can see.**

## Before every session

1. Close Unreal and Blender. Open files are locked, and Git can't update them.
2. Open the terminal in the main **Merry-Merry-Racersz-X** folder.
3. See where you are, then bring down anything new:

```
git status
git pull
```

`git status` names your branch and lists changed files. If it lists changes you want to keep, do "Save your work" before you pull.

## Save your work

1. Save everything in Unreal (Ctrl+Shift+S), then close it.
2. Look at what changed:

```
git status
```

3. Check the list. Stop if you see a song you don't have the rights to, a password, or a file you don't recognise.
4. Run these one at a time:

```
git add .
git commit -m "What I changed"
git push
```

5. Run `git status` again. It should say "nothing to commit" and "up to date".

## Start something new

Work on a branch, so `main` always holds a version that plays.

```
git switch main
git pull
git switch -c feature/short-name
```

The first push from a new branch is longer. After that, plain `git push` works.

```
git push -u origin feature/short-name
```

## Merge a branch into main

Only merge after you have played the game on that branch.

**On GitHub (easiest):** open the repo, choose **Compare & pull request**, check the list of files, then **Create pull request** and **Merge pull request**. Then, on your PC:

```
git switch main
git pull
```

**In the terminal:**

```
git switch main
git pull
git merge feature/short-name
git push
```

## Fix common problems

| What you see | What to do |
|---|---|
| Push rejected, "fetch first" | GitHub has something you don't. Run `git pull`, then `git push` |
| "Unable to unlink" or "Permission denied" | Unreal or Blender still has the file open. Close it and try again |
| Added a file by mistake, not committed yet | `git restore --staged "path/to/file"`. The file stays on your PC |
| Wrong commit message, not pushed yet | `git commit --amend -m "Better message"` |
| Want to undo a commit you already pushed | `git revert HEAD`, then `git push`. This adds a new commit that undoes the last one |
| "CONFLICT" in a `.py` or `.md` file | Open it, keep the right lines, delete the `<<<<`, `====` and `>>>>` lines, then `git add .` and `git commit` |
| "CONFLICT" in a `.uasset`, `.umap`, `.blend` or `.wav` | These can't be blended. While merging, keep one whole version: `git checkout --ours "file"` (the branch you are on) or `git checkout --theirs "file"` (the one coming in), then `git add .` and `git commit` |
| A merge went wrong and you want out | `git merge --abort` puts things back to before the merge |
| "This repository is over its data quota" | Large File Storage is full. Check GitHub > Settings > Billing |

## Commands that can lose work

Copy the whole project folder somewhere safe before using any of these.

| Command | What it destroys |
|---|---|
| `git push --force` | Replaces what is on GitHub with what is on your PC |
| `git reset --hard` | Throws away every change you haven't committed |
| `git restore .` | Throws away unsaved changes to files Git already knows |
| `git clean -fd` | Deletes new files that were never added |

## Keep your email private

Every commit you push shows the email Git is set to. To hide it:

1. On GitHub, open **Settings > Emails** and turn on **Keep my email addresses private**.
2. Copy the address shown there that ends in `users.noreply.github.com`.
3. Run this once, with that address:

```
git config --global user.email "PASTE-IT-HERE"
```

This covers new commits only. Older commits keep the email they were made with.
