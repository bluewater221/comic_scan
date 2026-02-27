import sys
import os

# Add the translator dir to sys.path
translator_dir = r"c:\Users\rajrc\Projects\Comic translator\manga-image-translator"
sys.path.append(translator_dir)

try:
    import manga_translator
    print("manga_translator imported successfully!")
    print(f"Module location: {manga_translator.__file__}")
except Exception as e:
    print(f"Import failed: {e}")
    import traceback
    traceback.print_exc()
