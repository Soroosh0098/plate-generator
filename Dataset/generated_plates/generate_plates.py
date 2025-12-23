from PIL import Image
import os
import random
import numpy as np
import cv2
import imutils
import csv
from tqdm import tqdm

numbers = [str(i) for i in range(0, 10)]
fonts = ['roya_bold', 'traffic_bold', 'yekan']
templates = [os.path.basename(os.path.splitext(template)[0])
             for template in os.listdir('../Templates')
             if template.endswith('.png')]
# Noises
noises = os.listdir('../Noises')

# Count of permutations
permutations = 5

def plateFromName(nameStr):
    numbers = []
    letters = []
    for char in nameStr:
        if char.isnumeric(): numbers.append(char)
        else: letters.append(char)
    return [*numbers[:2], ''.join(letters), *numbers[2:]]

# Returns a plate as a string
def getPlateName(n1, n2, l, n3, n4, n5, n6, n7):  # Still accept 8 parameters
    return f'{n1}{n2}{l}{n3}{n4}{n5}_{n6}{n7}'  # Added underscore to show separation

# Returns Address of a glyph image given font, and glyph name
def getGlyphAddress(font, glyphName):
    return f'../Glyphs/{font}/{glyphName}_trim.png'

# Returns an array containing a plate's letter and numbers:
# [number1, number2, letter, number3, number4, number5, right_number1, right_number2]
def getNewPlate():
    n1 = random.choice([str(i) for i in range(1, 10)])
    n2 = random.choice(numbers)
    l = random.choice(letters)
    n3 = random.choice(numbers)
    n4 = random.choice(numbers)
    n5 = random.choice(numbers)
    n6 = random.choice(numbers)  # First right-side number
    n7 = random.choice(numbers)  # Second right-side number
    return [n1, n2, l, n3, n4, n5, n6, n7]

# Genrate Noise
def applyNoise(plate):
    background = plate.convert("RGBA")
    noisyTemplates = []
    for noise in noises:
        newPlate = Image.new('RGBA', (600, 132), (0, 0, 0, 0))
        newPlate.paste(background, (0, 0))
        noise = Image.open(os.path.join('../Noises/', noise)).convert("RGBA")
        newPlate.paste(noise, (0, 0), mask=noise)
        noisyTemplates.append(newPlate)
    return noisyTemplates

# Generate Transformations of plates
def applyTransforms(plate):
    transformedTemplates = []
    plate = np.array(plate)
    # Rotating to clockwise
    for _ in range(3):
        result = imutils.rotate_bound(plate, random.randint(2, 7))
        result = Image.fromarray(result)
        transformedTemplates.append(result)
    # Rotating to anticlockwise
    for _ in range(3):
        result = imutils.rotate_bound(plate, random.randint(-7, -2))
        result = Image.fromarray(result)
        transformedTemplates.append(result)
    # Scaling up
    for _ in range(3):
        height, width, _ = plate.shape
        randScale = random.uniform(1.1, 1.3)
        result = cv2.resize(plate, None, fx=randScale, fy=randScale, interpolation=cv2.INTER_CUBIC)
        result = Image.fromarray(result)
        transformedTemplates.append(result)
    # Scaling down
    for _ in range(3):
        height, width, _ = plate.shape
        randScale = random.uniform(0.2, 0.6)
        result = cv2.resize(plate, None, fx=randScale, fy=randScale, interpolation=cv2.INTER_CUBIC)
        result = Image.fromarray(result)
        transformedTemplates.append(result)
    return transformedTemplates

idCounter = 0
total = len(fonts) * len(templates) * permutations * (1 + len(noises) * 13)
fontsProgBar = tqdm(total=total, desc='Generating Plate...')
for font in fonts:
    # Create font directory if not exists
    if not os.path.exists(font): os.mkdir(font)
    # Getting the letters list from nameMap csv
    letters = []
    with open(f'../Fonts/{font}_namesMap.csv') as nameMapCsv:
        reader = csv.reader(nameMapCsv)
        next(reader)  # Skipping header
        letters = [row[1] for row in reader if not row[1].isnumeric()]
    for template in templates:
        for i in range(permutations):
            idCounter += 1
            # Generate a plate as an array
            # e.g. ['3', '7', 'GAF', '8', '5', '3', '1', '9']
            plate = getNewPlate()
            # Get the plate name as string
            # e.g. 37_GAF_853_19 (with underscore showing separation)
            plateName = label = getPlateName(*plate)
            # Get Glyph images of plate characters
            glyphImages = []
            for glyph in plate:
                glyphImage = Image.open(getGlyphAddress(font, glyph)).convert("RGBA")
                glyphImages.append(glyphImage)
            # Create a blank image with size of templates
            # and add the background and glyph images
            newPlate = Image.new('RGBA', (600, 132), (0, 0, 0, 0))
            background = Image.open(f'../Templates/{template}.png').convert("RGBA")
            newPlate.paste(background, (0, 0))
            
            # SEPARATE MAIN PLATE CHARACTERS FROM RIGHT-SIDE NUMBERS
            main_glyphs = glyphImages[:6]  # First 6 characters (n1, n2, l, n3, n4, n5)
            right_glyphs = glyphImages[6:]  # Last 2 characters (n6, n7)
            
            # Calculate total glyph width and equal gap for MAIN PLATE
            total_main_glyph_w = sum(g.size[0] for g in main_glyphs)
            left_margin = 70
            right_margin = 160  # Keep original right margin for main plate
            available_w = 600 - left_margin - right_margin
            num_gaps_main = 5  # 6 characters have 5 gaps
            gap_main = max(0, (available_w - total_main_glyph_w) // num_gaps_main)
            
            # Add main plate characters with equal gap
            w = left_margin
            for i, glyph in enumerate(main_glyphs):
                glyph_y = (132 - glyph.size[1]) // 2
                newPlate.paste(glyph, (w, glyph_y), mask=glyph)
                w += glyph.size[0] + gap_main
            
            # ADD RIGHT-SIDE NUMBERS
            # Calculate random distance from right edge (10 to 140 pixels)
            right_distance = 120
            
            # Calculate total width of right-side numbers
            total_right_glyph_w = sum(g.size[0] for g in right_glyphs)
            
            # Calculate starting position for right-side numbers
            # We want them to end at (600 - right_distance)
            right_start_x = 600 - right_distance - 5  # 5px gap between the two numbers
            
            # Place the two right-side numbers
            right_x = right_start_x
            for glyph in right_glyphs:
                glyph_y = (132 - glyph.size[1]) // 2
                newPlate.paste(glyph, (right_x, glyph_y), mask=glyph)
                right_x += glyph.size[0] + 5  # 5px gap between numbers
            
            idCounter += 1
            # Save Simple Plate
            _newPlate = newPlate.resize((312, 70), Image.Resampling.LANCZOS)
            fontsProgBar.update(1)
            _newPlate.save(f"{font}/{plateName}_{template.split('-')[1]}{random.randint(0, 20)}{idCounter}.png")
            idCounter += 1
            noisyTemplates = applyNoise(newPlate)
            for noisyTemplate in noisyTemplates:
                idCounter += 1
                fontsProgBar.update(1)
                _noisyTemplate = noisyTemplate.resize((312, 70), Image.Resampling.LANCZOS)
                _noisyTemplate.save(f"{font}/{plateName}_{template.split('-')[1]}{random.randint(0, 20)}{idCounter}.png")
                transformedTemplates = applyTransforms(noisyTemplate)
                for transformedTemplate in transformedTemplates:
                    idCounter += 1
                    _transformedTemplate = transformedTemplate.resize((312, 70), Image.Resampling.LANCZOS)
                    fontsProgBar.update(1)
                    _transformedTemplate.save(f"{font}/{plateName}_{template.split('-')[1]}{random.randint(0, 20)}{idCounter}.png")
fontsProgBar.close()