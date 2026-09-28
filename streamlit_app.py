"""Streamlit Community Cloud Entry Point.

Ensures seamless deployment on share.streamlit.io by providing the root streamlit_app.py.
"""

import os
import sys
from pathlib import Path
import runpy

# Ensure root directory is on sys.path
root_dir = Path(__file__).resolve().parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

# Run the application logic from app/streamlit_app.py
target_script = root_dir / "app" / "streamlit_app.py"
runpy.run_path(str(target_script), run_name="__main__")
