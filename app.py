import os
import sys
import runpy

inner_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fakeNewsDetector")
if os.path.exists(inner_dir):
    os.chdir(inner_dir)
    sys.path.insert(0, inner_dir)
    inner_app = os.path.join(inner_dir, "app.py")
    runpy.run_path(inner_app, run_name="__main__")
else:
    print(f"Error: Directory '{inner_dir}' not found.")
