import os
import sys
import subprocess
import shutil
import gc
import time
from PIL import Image

# Optimization: Limit CPU threads for heavy ML tasks to prevent overheating
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

# Paths
PROJECT_DIR = r"c:\Users\rajrc\Projects\Comic translator"
MANGA_TRANSLATOR_DIR = os.path.join(PROJECT_DIR, "manga-image-translator")
VENV_PYTHON = os.path.join(PROJECT_DIR, ".venv", "Scripts", "python.exe")

def run_upscale(input_dir, output_dir):
    """
    Placeholder for Real-ESRGAN or similar upscaler.
    For now, we will use a simple PIL resize or just copy the files.
    """
    print(f"Upscaling images from {input_dir} to {output_dir}...")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    for filename in os.listdir(input_dir):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            img = Image.open(os.path.join(input_dir, filename))
            # 2x upscale with Lanczos
            new_size = (img.width * 2, img.height * 2)
            img = img.resize(new_size, Image.Resampling.LANCZOS)
            img.save(os.path.join(output_dir, filename), quality=95)

def run_translation(input_dir, output_dir, lang="en"):
    """
    Runs the manga-image-translator CLI with optimizations for low RAM/CPU.
    """
    print(f"Translating images from {input_dir} to {output_dir}...")
    
    config_file = os.path.join(PROJECT_DIR, "engine_config.json")
    
    # Global flags like --verbose must come BEFORE the sub-command 'local'
    # Correct structure: python -m manga_translator [GLOBAL_FLAGS] local [LOCAL_FLAGS]
    cmd = [
        VENV_PYTHON,
        "-m", "manga_translator",
        "--verbose",
        "local",
        "-i", input_dir,
        "-o", output_dir,
        "--config-file", config_file,
        "--overwrite"
    ]
    
    # We run from the repo dir to ensure all imports work
    env = os.environ.copy()
    env["PYTHONPATH"] = MANGA_TRANSLATOR_DIR
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=MANGA_TRANSLATOR_DIR, env=env)
        if result.returncode != 0:
            print(f"Command failed with return code {result.returncode}")
            print(f"STDOUT: {result.stdout}")
            print(f"STDERR: {result.stderr}")
            sys.exit(result.returncode)
        print(result.stdout)
    except Exception as e:
        print(f"An error occurred: {e}")
        raise
    
    # Force GC after heavy task
    gc.collect()

def create_pdf(image_dir, output_pdf):
    print(f"Creating PDF: {output_pdf}")
    images = []
    files = sorted([f for f in os.listdir(image_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    for f in files:
        img_path = os.path.join(image_dir, f)
        images.append(Image.open(img_path).convert('RGB'))
    
    if images:
        images[0].save(output_pdf, save_all=True, append_images=images[1:])
        print("PDF created successfully.")
    else:
        print("No images found to convert.")

def main(url_or_path=None):
    if not url_or_path:
        url_or_path = os.path.join(PROJECT_DIR, "relationship-reversal-chapter-96")
    
    if not os.path.exists(url_or_path):
        print(f"Error: Path {url_or_path} does not exist.")
        return

    work_dir = os.path.join(PROJECT_DIR, "temp_work")
    upscale_dir = os.path.join(work_dir, "upscaled")
    translated_dir = os.path.join(work_dir, "translated")
    
    if os.path.exists(work_dir):
        shutil.rmtree(work_dir)
    os.makedirs(work_dir)
    
    # 1. Upscale
    run_upscale(url_or_path, upscale_dir)
    
    # 2. Translate
    # Note: Use 'en' for English. The engine supports many languages.
    run_translation(upscale_dir, translated_dir, lang="en")
    
    # 3. Final PDF
    output_pdf = os.path.join(PROJECT_DIR, "relationship-reversal-chapter-96-ultimate.pdf")
    create_pdf(translated_dir, output_pdf)
    
    # Cleanup temp work
    # shutil.rmtree(work_dir)
    print(f"DONE! Final PDF: {output_pdf}")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else None
    main(target)
