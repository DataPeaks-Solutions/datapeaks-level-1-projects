# Bugs hit while building this project

## 1. Venv would not activate in PowerShell
- Broken: running `activate` did nothing, Python still pointed to the system install
- Fixed: use `Activate.ps1` in PowerShell, then check with `sys.prefix`

## 2. OSError: Cannot save file into a non-existent directory: 'data'
- Broken: script saved to `data/` but the folder did not exist, and the script was inside `data` itself
- Fixed: create the `data` folder and keep the script in the project root

## 3. Same drug counted under many spellings
- Broken: Aspirin, Aspirin 81 MG, Aspirin 325 MG were separate bars
- Fixed: strip dose text from names and sum the counts