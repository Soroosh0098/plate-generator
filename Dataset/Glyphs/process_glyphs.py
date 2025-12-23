import os
from wand.image import Image, Color
from tqdm import tqdm
import json

fonts = ['roya_bold', 'traffic_bold', 'yekan']
fontsProgBar = tqdm(total=len(fonts), desc='Fonts')
for font in fonts:
    print(font)
    # Getting list of old _trim images and delete them
    oldProcessedImages = [image for image in os.listdir(font) if image.endswith('_trim.png')]
    for image in oldProcessedImages:
        os.remove(os.path.join(font, image))
  
    # for each glyph image, remove the background and trim the image
    images = [image for image in os.listdir(font) if image.endswith('.png')]
    # Define colors
    white = Color("#ffffff")
    glyphProgBar = tqdm(total=len(images), desc='Glyphs', leave=False)
    widths = {}
    for image in images:
        # Read the image
        with Image(filename=os.path.join(font, image)) as glyphImage:
            # Remove the background
            glyphImage.transparent_color(white, alpha=0.0, fuzz=0, invert=False)
            # Trim the image
            glyphImage.trim()
          
            # If glyph is a Number resize it to 87 pixel height(35 for zero).
            # otherwise 58 pixel height.
            if os.path.splitext(image)[0].isnumeric():
                if os.path.splitext(image)[0] == '0': glyphImage.transform(resize='x35')
                else: glyphImage.transform(resize='67x70')
            else:
                glyphImage.transform(resize='90x70')
            glyphImage.save(filename=os.path.join(font, f'{image.split(".")[0]}_trim.png'))
            widths[os.path.splitext(image)[0]] = glyphImage.width
        glyphProgBar.update(1)
    glyphProgBar.close()
    with open(os.path.join(font, 'widths.json'), 'w') as f:
        json.dump(widths, f)
    fontsProgBar.update(1)
fontsProgBar.close()