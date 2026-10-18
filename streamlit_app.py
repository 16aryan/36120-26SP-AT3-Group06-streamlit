"""Streamlit Community Cloud Root Entry Point.

Ensures seamless deployment on share.streamlit.io whether configured
with 'streamlit_app.py' or 'app/main.py'.
"""

import sys
from pathlib import Path
import runpy

root_dir = Path(__file__).resolve().parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

target_script = root_dir / "app" / "main.py"
runpy.run_path(str(target_script), run_name="__main__")
