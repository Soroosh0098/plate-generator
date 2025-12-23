# Plate Generator - Enhanced Version

This is a modified version of the Iranian license plate generator with improved character positioning, better glyph processing, enhanced functionality, and OCR training dataset creation.

## 🎯 **Key Modifications Made**

### **1. Main Character Spacing Enhancement (generate_plates.py)**

**Problem in Original:** Characters on the main plate were not evenly spaced.
**Solution:** Implemented dynamic gap calculation for equal spacing between all 6 main characters.

```python
# Calculate total glyph width and equal gap for MAIN PLATE
total_main_glyph_w = sum(g.size[0] for g in main_glyphs)
left_margin = 70
right_margin = 160
available_w = 600 - left_margin - right_margin
num_gaps_main = 5  # 6 characters have 5 gaps
gap_main = max(0, (available_w - total_main_glyph_w) // num_gaps_main)
```

### **2. Right-Side Numbers Positioning (generate_plates.py)**

**Problem in Original:** Right-side numbers (Iran/region codes) had fixed or incorrect positioning.
**Solution:** Added proper positioning logic for the two right-side numbers with configurable distance from the edge.

```python
# ADD RIGHT-SIDE NUMBERS
right_distance = 120  # Distance from right edge
total_right_glyph_w = sum(g.size[0] for g in right_glyphs)
right_start_x = 600 - right_distance - 5  # 5px gap between numbers

# Place the two right-side numbers
right_x = right_start_x
for glyph in right_glyphs:
    glyph_y = (132 - glyph.size[1]) // 2
    newPlate.paste(glyph, (right_x, glyph_y), mask=glyph)
    right_x += glyph.size[0] + 5  # 5px gap between numbers
```

### **3. Glyph Processing Improvements (process_glyphs.py)**

- **Clear separation** of main plate characters (positions 1-6) from right-side numbers (positions 7-8)
- **Better variable naming** for clarity (`main_glyphs`, `right_glyphs`)
- **Maintained backward compatibility** with existing plate naming convention

### **4. New Feature: OCR Training Dataset Creator (crop_characters.py)**

**Problem:** No automated way to create training data for plate character recognition.
**Solution:** Added intelligent character cropping system with width-based alignment.

```python
# Intelligent cropping using glyph width data
widths_path = os.path.join(glyph_path, 'widths.json')
with open(widths_path, 'r') as f:
    widths_large = json.load(f)

# Compute exact character positions using width data
total_glyph_w = sum(widths_large.get(c, 0) for c in chars)
gap_large = max(0, (available_w_large - total_glyph_w) // num_gaps)

# Add random variations for data augmentation
width1 = random.uniform(nominal_start, nominal_start + 0.5)
width2 = random.uniform(nominal_end, nominal_end + 3.0)
```

#### **Features of the cropping system:**

- **Width-based alignment:** Uses `widths.json` for precise character localization
- **Random variations:** Adds small randomness for data augmentation
- **Structured output:** Saves to organized folder structure by character
- **Progress tracking:** Visual progress bar with tqdm
- **Balanced dataset:** Optional balanced dataset creation

## 📁 **Complete File Structure**

```
plate_generator/
├── generate_plates.py          # Modified plate generator
├── process_glyphs.py           # Enhanced glyph processor
├── crop_characters.py          # NEW: OCR dataset creator
├── README.md                   # This documentation
├── fonts/                      # Font directories
│   ├── roya_bold/
│   │   ├── *.png               # Glyph images
│   │   ├── *_trim.png          # Processed glyphs
│   │   └── widths.json         # Auto-generated width data
│   ├── traffic_bold/
│   └── yekan/
├── generated_plates/           # Generated plate images
│   ├── roya_bold/
│   ├── traffic_bold/
│   └── yekan/
├── trainingset/               # Raw cropped characters
│   ├── 0/                     # All '0' characters
│   ├── 1/                     # All '1' characters
│   ├── ...                    # etc.
│   └── Z/                     # All letter characters
├── ocr_dataset_balanced/      # Balanced dataset (100 per class)
├── requirements.txt           # Updated dependencies
├── CHANGELOG.md              # Version history
├── example_usage.py          # Usage examples
└── config.json               # Configuration file
```

## 🚀 **Complete Workflow**

### **Step 1: Install Dependencies**

```bash
pip install Pillow numpy opencv-python imutils tqdm Wand
```

### **Step 2: Process Glyphs**

```bash
python process_glyphs.py
# Creates trimmed glyphs and widths.json for each font
```

### **Step 3: Generate Plates**

```bash
python generate_plates.py
# Generates full plate images in generated_plates/
```

### **Step 4: Create OCR Training Dataset**

```bash
python crop_characters.py
# Creates two datasets:
# 1. trainingset/ - All cropped characters
# 2. ocr_dataset_balanced/ - Balanced subset (100 per class)
```

## 🆕 **New: crop_characters.py Features**

### **Intelligent Cropping Algorithm**

The script uses the width data from `widths.json` to compute exact character positions:

```python
# For a plate like "12ABC34_56_car.png":
# 1. Parse: left_digits="12", plate_glyph="ABC", right_digits="34"
# 2. Characters: ['1', '2', 'ABC', '3', '4'] (note: multi-letter glyph)
# 3. Calculate positions using known widths
# 4. Crop with random variations for robustness
```

### **Output Structure**

```
trainingset/
├── 0/                    # All '0' characters
│   ├── 0_1.png
│   ├── 0_2.png
│   └── ...
├── 1/                    # All '1' characters
├── ...
├── A/                    # Letter 'A' characters
├── B/                    # Letter 'B' characters
└── ...                   # etc.
```

### **Balanced Dataset Creation**

Creates a balanced subset with exactly 100 images per character class:

```python
# From the full trainingset, create balanced subset
for subdir in subdirs:
    # Copy up to 100 images per class
    for filename in os.listdir(foldername):
        if ii >= 100:
            break
        shutil.copy(...)
```

## 🔧 **Configuration Options**

### **In crop_characters.py:**

```python
# Modify these parameters as needed:
platespath = "generated_plates"      # Source of generated plates
dataset_folder = "trainingset"       # Output for all crops
dest_folder = "ocr_dataset_balanced" # Output for balanced subset

# Scaling and margins (should match generate_plates.py)
scale_factor = 312 / 600.0          # From original 600px to output 312px
left_margin_large = 70
right_margin_large = 160
```

### **Data Augmentation Settings:**

```python
# Random crop variations (in pixels)
width1 = random.uniform(nominal_start, nominal_start + 0.5)   # Left offset
width2 = random.uniform(nominal_end, nominal_end + 3.0)       # Right offset
# Adjust these values for more/less variation
```

## 📊 **Dataset Statistics**

### **Typical Output Sizes:**

- **Full dataset:** ~10,000-50,000 images (varies by settings)
- **Balanced dataset:** Fixed 100 images per character class
- **Character classes:** 10 digits + Persian letters (varies by font)

### **Quality Features:**

1. **Precise cropping:** Uses actual glyph width data
2. **Consistent naming:** `{character}_{index}.png`
3. **RGBA format:** Preserves transparency
4. **Standard size:** Based on original plate dimensions

## 📈 **Performance Improvements**

| Feature                 | Before          | After                  |
| ----------------------- | --------------- | ---------------------- |
| **OCR Training Data**   | Manual cropping | Automated pipeline     |
| **Dataset Balance**     | Unbalanced      | Balanced subsets       |
| **Character Alignment** | Manual/guess    | Precise width-based    |
| **Data Augmentation**   | None            | Random crop variations |

## 🔄 **Complete Pipeline Diagram**

```
Glyph Images → process_glyphs.py → Trimmed Glyphs + widths.json
                ↓
          generate_plates.py → Full Plate Images
                ↓
        crop_characters.py → Individual Character Images
                ↓
         OCR Model Training → Plate Recognition System
```

## 🎯 **Use Cases**

1. **OCR Training:** Perfect for training Persian/Arabic character recognition
2. **Data Augmentation:** Generate unlimited training samples
3. **Layout Testing:** Test different plate layouts and fonts
4. **Font Analysis:** Compare character widths across fonts

## 🤝 **Contributing**

If you want to contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 **License**

Same as original repository.

## 🙏 **Acknowledgments**

- Original codebase from [https://github.com/amirmgh1375/iranian-license-plate-recognition]
- Modifications by Soroosh Davoodi for improved plate layout
