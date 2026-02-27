
import os
import sys
import time
import zipfile
import shutil
from PIL import Image
from datetime import datetime

# Add JMTrans src to path so we can import its modules
PROJECT_DIR = r"c:\Users\rajrc\Projects\Comic translator"
JMTRANS_SRC = os.path.join(PROJECT_DIR, "JMTrans", "src")
sys.path.append(JMTRANS_SRC)

# Configuration
URL = "https://mangaforfree.com/manga/relationship-reversal/chapter-96-raw/"
TARGET_DIR = os.path.join(PROJECT_DIR, "relationship-reversal-chapter-96")

def extract_and_convert_to_pdf(zip_path, output_pdf):
    extract_dir = os.path.join(TARGET_DIR, "temp_extract")
    os.makedirs(extract_dir, exist_ok=True)
    
    print(f"Extracting {zip_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
    
    # Find all images
    images = []
    # Sort files to maintain order
    for root, dirs, files in os.walk(extract_dir):
        for file in sorted(files):
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                img_path = os.path.join(root, file)
                images.append(Image.open(img_path).convert('RGB'))
    
    if images:
        print(f"Creating PDF: {output_pdf}")
        images[0].save(output_pdf, save_all=True, append_images=images[1:])
        print("PDF created successfully.")
    else:
        print("No images found to convert.")
    
    # Clean up
    shutil.rmtree(extract_dir)

def run_translation():
    print("Initializing JMTrans Core...")
    from manga_translator import MangaTranslator
    from ini_handler import IniHandler

    iniHandler = IniHandler()
    setting = iniHandler.getCurrentSetting()
    
    # Explicitly set preferences
    setting["Translator"] = "google"
    setting["OCR"] = "windowocr" # Assuming windowocr is installed as per previous conversation
    setting["Language"] = "english"
    
    print(f"Starting translation for: {URL}")
    translator = MangaTranslator(URL, setting)
    
    # This will download, translate, and save ZIP to Downloads
    result = translator.processTranslation()
    
    if result == 1:
        print("Translation complete.")
        # The zip is saved to Downloads. We can find it by looking for the manga name.
        # However, processTranslation returns 1 on success but doesn't return the path.
        # But wait, JMTrans puts it in the 'Downloads' folder.
        return True
    else:
        print("Translation failed.")
        return False

def get_latest_zip_in_downloads():
    if os.name == 'nt':
        import winreg
        sub_key = r'SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders'
        downloads_guid = '{374DE290-123F-4565-9164-39C4925E467B}'
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub_key) as key:
            downloads_path = winreg.QueryValueEx(key, downloads_guid)[0]
    else:
        downloads_path = os.path.join(os.path.expanduser('~'), 'downloads')
        
    files = [os.path.join(downloads_path, f) for f in os.listdir(downloads_path) if f.endswith('.zip')]
    if not files:
        return None
    return max(files, key=os.path.getmtime)

def main():
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR)

    # Initial zip to check for new ones
    initial_zip = get_latest_zip_in_downloads()

    if run_translation():
        print("Looking for the output ZIP...")
        # Give it a moment to finish writing
        time.sleep(5)
        new_zip = get_latest_zip_in_downloads()
        
        if new_zip and new_zip != initial_zip:
            print(f"Processing Result ZIP: {new_zip}")
            shutil.copy(new_zip, TARGET_DIR)
            
            pdf_path = os.path.join(TARGET_DIR, "relationship-reversal-chapter-96.pdf")
            extract_and_convert_to_pdf(new_zip, pdf_path)
            print(f"DONE! Everything is in: {TARGET_DIR}")
        else:
            print("Could not find the new ZIP file in Downloads.")

if __name__ == "__main__":
    main()
