# Bet Extractor

This project is a Python script for extracting and formatting sports betting information from images using OCR.

## Features
- Uses **pytesseract** to perform OCR on images of betting slips or screenshots.  
- Preprocesses images (grayscale, resize, filtering) to improve OCR accuracy.  
- Cleans and normalizes extracted text for easier parsing.  
- Parses betting lines (players, actions, values, bet types, quarters, etc.).  
- Handles special cases such as:
  - Same Game Parlays  
  - Yardage types (Passing, Receiving, Rushing)  
  - Strikeouts, Hits, Total Bases, Touchdowns  
  - Quarter-specific bets (1st, 2nd, 3rd, 4th QTR)  
- Formats extracted bets into clean text.  
- Copies the final output directly to the system clipboard for easy pasting.

## Requirements
- Python 3.x
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed on your system  
  - Update the path to the executable in the script (`pytesseract.pytesseract.tesseract_cmd`).  
- Dependencies:
  ```bash
  pip install pytesseract pillow pyperclip
  ```

## Usage
1. Place your images in the directory specified in the script (default:  
   `C:\Users\menab\Desktop\new-extractor\images`).  
2. Run the script:
   ```bash
   python bet_extractor.py
   ```
3. The script will:
   - Process each image  
   - Extract and format bets  
   - Copy the results to your clipboard  
   - Print the results to the console  

## File Overview
- **bet_extractor.py** – Main script containing:
  - `preprocess_image`: Improves OCR accuracy.  
  - `extract_bets_from_image`: Runs OCR on the processed image.  
  - `preprocess_extracted_text`: Cleans raw OCR text.  
  - `parse_and_format_bets`: Extracts structured bet information.  
  - `copy_to_clipboard`: Copies output to system clipboard.  
  - `main`: Orchestrates the entire pipeline.  

## Example Output
```
## BET 1
LeBron James Over 27.5 Points
Anthony Davis To Record 10+ Rebounds
Shohei Ohtani To Hit A Home Run
```

## Notes
- Ensure Tesseract OCR is installed and the path is set correctly.  
- The script is tailored for common sports betting formats but may need regex adjustments for new bet types or formats.
