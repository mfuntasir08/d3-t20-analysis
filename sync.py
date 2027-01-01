import subprocess
from datetime import datetime
from pathlib import Path
import pandas as pd

EXCEL_FILE = "d3_master.xlsx"
OUTPUT_DIR = Path("data")
OUTPUT_DIR.mkdir(exist_ok=True)

# 1. Export every Excel tab to a clean CSV
sheets = pd.read_excel(EXCEL_FILE, sheet_name=None)
for sheet_name, df in sheets.items():
    csv_name = f"{sheet_name.strip().lower().replace(' ', '_')}.csv"
    df.to_csv(OUTPUT_DIR / csv_name, index=False)

# 2. Stage changes and push only if something changed
subprocess.run(
    ["git", "add", EXCEL_FILE, str(OUTPUT_DIR), ".gitignore", "sync.py", "sync.bat", "watch_sync.py", "start_watcher.bat"],
    check=True,
)
status = subprocess.run(["git", "diff", "--cached", "--quiet"])

if status.returncode != 0:
    msg = f"Update D3 data ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
    subprocess.run(["git", "commit", "-m", msg], check=True)
    subprocess.run(["git", "push"], check=True)
    print("Synced to GitHub:", msg)
else:
    print("No changes detected.")