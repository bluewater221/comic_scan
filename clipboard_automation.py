
import os
import time
import pyperclip
import zipfile
import shutil
from PIL import Image

# Configuration
URL = "https://mangaforfree.com/manga/relationship-reversal/chapter-96-raw/"
DOWNLOADS_DIR = os.path.join(os.environ['USERPROFILE'], 'Downloads')
PROJECT_DIR = r"c:\Users\rajrc\Projects\Comic translator"
TARGET_DIR = os.path.join(PROJECT_DIR, "relationship-reversal-chapter-96")
EXE_PATH = os.path.join(PROJECT_DIR, "JMTrans_Release", "JMTrans.exe")

def get_latest_zip(directory):
    files = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith('.zip')]
    if not files:
        return None
    return max(files, key=os.path.getmtime)

def extract_and_convert_to_pdf(zip_path, output_pdf):
    extract_dir = os.path.join(TARGET_DIR, "temp_extract")
    os.makedirs(extract_dir, exist_ok=True)
    
    print(f"Extracting {zip_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
    
    # Find all images
    images = []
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

def main():
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR)

    print("Launching JMTrans...")
    os.startfile(EXE_PATH)
    time.sleep(10) # Wait for it to load

    print(f"Copying URL to clipboard: {URL}")
    pyperclip.copy(URL)
    print("URL copied. JMTrans should detect it and start translation.")

    initial_zip = get_latest_zip(DOWNLOADS_DIR)
    print("Waiting for translation to finish (this will take several minutes)...")
    
    # Translation can take a while, wait up to 20 minutes
    timeout = 1200 # 20 minutes
    start_time = time.time()
    
    while (time.time() - start_time) < timeout:
        current_zip = get_latest_zip(DOWNLOADS_DIR)
        if current_zip and current_zip != initial_zip:
            print(f"\nFound new ZIP: {current_zip}")
            time.sleep(5) # Wait for file to be fully written
            
            # Move ZIP to target dir
            shutil.copy(current_zip, TARGET_DIR)
            
            # Convert to PDF
            pdf_name = os.path.basename(TARGET_DIR) + ".pdf"
            output_pdf = os.path.join(TARGET_DIR, pdf_name)
            extract_and_convert_to_pdf(current_zip, output_pdf)
            print(f"SUCCESS! Output folder: {TARGET_DIR}")
            return
        
        time.sleep(10)
        print(".", end="", flush=True)

    print("\nTimeout reached. Translation might have failed or took too long.")

if __name__ == "__main__":
    main()
