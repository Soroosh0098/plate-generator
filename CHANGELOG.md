# Changelog

## [3.0.0] - 2025-12-20

### Major Addition

- **Added OCR training dataset creator** (`crop_characters.py`)
- **Complete pipeline** from glyph processing to OCR training data

### Added

- Intelligent character cropping using width data
- Automated dataset creation with folder structure
- Balanced dataset generation (100 samples per class)
- Random crop variations for data augmentation
- Progress tracking with tqdm

### Features

- **Precise localization:** Uses `widths.json` for exact character positions
- **Organized output:** Hierarchical folder structure by character
- **Two datasets:** Full dataset + balanced subset
- **Scalable:** Handles multiple fonts and large numbers of plates

## [2.0.0] - 2025-12-18

### Major Changes

- **Complete rewrite of glyph processor** from PythonMagick to Wand
- **Added width tracking** with JSON export for all glyphs
- **Expanded font support** from 1 to 3 fonts

### Added

- Automatic width measurement for all glyphs
- JSON width data files (`widths.json`)
- Support for `traffic_bold` and `yekan` fonts
- Context manager usage for better resource handling
- Comprehensive documentation

### Changed

- **Dependency change:** PythonMagick → Wand (ImageMagick)
- Improved transparency removal algorithm
- Better error handling and logging
- Cleaner, more maintainable code structure

### Fixed

- Installation issues with PythonMagick
- Inconsistent glyph processing
- Memory management problems

## [1.0.0] - 2025-12-10

### Added

- Equal spacing algorithm for main plate characters
- Configurable positioning for right-side numbers
- Clear separation between main and right-side characters

### Changed

- Improved character positioning logic
- Enhanced code readability with better variable names

### Fixed

- Inconsistent spacing in original layout
- Right-side numbers positioning issues
