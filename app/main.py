"""UTS 36120 AT3 Streamlit Entry Point (Specification Compatibility)."""

import os
import sys
from pathlib import Path
import runpy

# Ensure root directory is on sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

# Execute the application
runpy.run_path(str(Path(__file__).resolve().parent / "streamlit_app.py"), run_name="__main__")
