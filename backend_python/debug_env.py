import sys
import os
print("Executable:", sys.executable)
print("Path:", sys.path)
try:
    import fastapi
    print("FastAPI:", fastapi.__file__)
except ImportError as e:
    print("FastAPI import error:", e)
    # Check site-packages
    site_packages = [p for p in sys.path if 'site-packages' in p]
    if site_packages:
        print("Listing site-packages:", site_packages[0])
        try:
            print(os.listdir(site_packages[0]))
        except:
            print("Cannot list site-packages")
