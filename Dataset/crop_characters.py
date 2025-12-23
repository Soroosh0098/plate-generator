import os
import random
import shutil
from PIL import Image
import re
import json
from tqdm import tqdm

platespath = "generated_plates"
fonts = ['roya_bold', 'traffic_bold', 'yekan']
dataset_folder = "trainingset"
os.makedirs(dataset_folder, exist_ok=True)
indx = 1

scale_factor = 312 / 600.0
left_margin_large = 70
right_margin_large = 160
plate_large_width = 600
available_w_large = plate_large_width - left_margin_large - right_margin_large
num_gaps = 5

# Pre-count total crops for progress bar
total_crops = 0
for font in fonts:
    font_plate_path = os.path.join(platespath, font)
    if not os.path.exists(font_plate_path):
        continue
    num_plates = len([f for f in os.listdir(font_plate_path) if f.lower().endswith('.png')])
    total_crops += num_plates * 6  # assuming 6 chars per plate

prog_bar = tqdm(total=total_crops, desc='Cropping Characters...')

for font in fonts:
    font_plate_path = os.path.join(platespath, font)
    if not os.path.exists(font_plate_path):
        print(f"Skipping missing folder: {font_plate_path}")
        continue
    # Load widths; assume glyph folder is named same as font
    glyph_path = os.path.join('./Glyphs', font)  # Change to correct path if needed, e.g., os.path.join('../Glyphs', font)
    widths_path = os.path.join(glyph_path, 'widths.json')
    if not os.path.exists(widths_path):
        print(f"Skipping missing widths.json for {font}")
        continue
    with open(widths_path, 'r') as f:
        widths_large = json.load(f)
    for imgname in os.listdir(font_plate_path):
        if not imgname.lower().endswith('.png'):
            continue
        match = re.match(r'^(\d{2})([A-Z]+)(\d{3})_.*\.png$', imgname)
        if not match:
            continue
        left_digits = match.group(1)
        plate_glyph = match.group(2)
        right_digits = match.group(3)
        chars = [left_digits[0], left_digits[1], plate_glyph, right_digits[0], right_digits[1], right_digits[2]]
        # Compute gap
        total_glyph_w = sum(widths_large.get(c, 0) for c in chars)
        gap_large = max(0, (available_w_large - total_glyph_w) // num_gaps)
        # Compute nominal starts large
        nominal_starts_large = [left_margin_large]
        for c in chars[:-1]:
            w = widths_large.get(c)
            if w is None:
                print(f"Missing width for {c} in {font}")
                break
            nominal_starts_large.append(nominal_starts_large[-1] + w + gap_large)
        else:  # If no break
            img_path = os.path.join(font_plate_path, imgname)
            plate_img = Image.open(img_path).convert("RGBA")
            width, height = plate_img.size  # Should be 312x70
            for i, label in enumerate(chars):
                nominal_start_large = nominal_starts_large[i]
                nominal_end_large = nominal_start_large + widths_large[label]
                nominal_start = nominal_start_large * scale_factor
                nominal_end = nominal_end_large * scale_factor
                width1 = random.uniform(nominal_start, nominal_start + 0.5)
                width2 = random.uniform(nominal_end, nominal_end + 3.0)
                plate_letter = plate_img.crop((width1, 0, width2, height))
                savefolder = os.path.join(dataset_folder, label)
                os.makedirs(savefolder, exist_ok=True)
                plate_letter.save(
                    os.path.join(savefolder, f"{label}_{indx}.png")
                )
                indx += 1
                prog_bar.update(1)

prog_bar.close()

dest_folder = "ocr_dataset_balanced"
# Assuming source is trainingset2
dataset_folder = "trainingset2"  # Assuming this is the correct source folder; change if needed
for dirname, subdirs, filenames in os.walk(dataset_folder):
    for subdir in subdirs:
        foldername = os.path.join(dataset_folder, subdir)
        target_foldername = os.path.join(dest_folder, subdir)
        if not os.path.exists(target_foldername):
            os.makedirs(target_foldername)
        ii = 0
        for filename in os.listdir(foldername):
            if ii >= 100:
                break
            shutil.copy(os.path.join(foldername, filename), os.path.join(target_foldername, filename))
            ii += 1