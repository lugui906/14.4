import sys
import os
print("sys._MEIPASS:", getattr(sys, '_MEIPASS', 'Not available'))
print("sys.executable:", sys.executable)
print("sys.frozen:", getattr(sys, 'frozen', False))

# Check if running as bundled
if hasattr(sys, '_MEIPASS'):
    meipass = sys._MEIPASS
    print("\nFiles in _MEIPASS:")
    for f in os.listdir(meipass):
        if f.endswith(('.png', '.mp3', '.ico', '.py')):
            print(f"  {f}")
