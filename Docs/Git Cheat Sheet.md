# Git Cheat Sheet

Always open the terminal in the main **Merry-Merry-Racersz-X** folder.

## Every time you want to back up

Save everything in Unreal first (Ctrl+Shift+S). Then run these one at a time:

```
git add .
git commit -m "What I changed"
git push
```

| Command | What it does |
|---|---|
| `git add .` | Picks up every changed file. The dot means everything in this folder |
| `git commit -m "..."` | Saves a version on your PC. The quotes hold your note about what changed |
| `git push` | Sends your saved versions to GitHub |

## Handy ones

| Command | What it does |
|---|---|
| `git status` | Shows what changed since the last save |
| `git log --oneline` | Lists your saved versions |
| `git pull` | Brings down changes from GitHub, like after merging a branch |

## First-time setup (December 23, 2026)

- [x] `git lfs install` turned on Large File Storage, for big Unreal and Blender files
- [x] `git init` made this folder a repo
- [x] `git add .` picked up every file
- [x] `git commit -m "First commit"` saved the first version
- [x] `git remote add origin ADDRESS` linked this folder to the GitHub repo
- [x] `git branch -M main` named the main branch "main"
- [ ] `git push -u origin main --force` sends it all to GitHub

> [!warning] `--force` is for the first push only
> It replaces what is on GitHub with what is on your PC. After that, use plain `git push`.

## Good to know

- "LF will be replaced by CRLF" is harmless. It is only about Windows line endings.
- To paste in the terminal, try right-click, Ctrl+V or Ctrl+Shift+V.
- When streaming, hide the screen for GitHub sign-ins, tokens, `git config --list` (shows your email) and folder paths (show your Windows name).
