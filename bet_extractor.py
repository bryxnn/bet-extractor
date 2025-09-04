import pytesseract
from PIL import Image, ImageFilter
import pyperclip
import os
import re

pytesseract.pytesseract.tesseract_cmd = r'D:\Tesseract-OCR\tesseract.exe'

def preprocess_image(image_path):
    image = Image.open(image_path)
    image = image.convert('L')
    image = image.resize((image.width * 2, image.height * 2), Image.LANCZOS)
    image = image.point(lambda p: p * 1.5)
    image = image.filter(ImageFilter.MedianFilter(size=3))
    return image

def extract_bets_from_image(image_path):
    processed_image = preprocess_image(image_path)
    extracted_text = pytesseract.image_to_string(processed_image)
    return extracted_text

def preprocess_extracted_text(text):
    text = re.sub(r'\n(?=\w)', ' ', text)
    return text

def parse_and_format_bets(extracted_text):
    lines = extracted_text.splitlines()
    bets = []

    bet_pattern = re.compile(
        r'(?P<player>[A-Za-z\s.-]+)\s*(?P<action>(To Score|To Record|Over|Under|To Hit A Home Run|\d*[\+\*]?))\s*(?P<value>\d+(\.\d+)?)?(\s*(?P<bet_type>(Made Threes|REB \+ AST|PTS \+ REB|Points|Rebounds|Assists|REB|AST|Passing Yards|Receiving Yards|Rushing Yards|Receptions|Touchdowns|Yards|Strikeouts|Hit|TOTAL BASES)?))?',
        re.IGNORECASE
    )

    yard_type_pattern = re.compile(r'(RECEIVING|RUSHING|PASSING) YDS', re.IGNORECASE)
    quarter_pattern = re.compile(r'(\d+)(ST|ND|RD|TH) QTR', re.IGNORECASE)
    home_run_pattern = re.compile(r'(.*) to hit a home run', re.IGNORECASE)
    players_combine_pattern = re.compile(r'(.*) players to combine for a home run', re.IGNORECASE)

    global_quarter_info = ""
    if "1ST QTR" in extracted_text.upper():
        global_quarter_info = "1ST QTR"
    elif "2ND QTR" in extracted_text.upper():
        global_quarter_info = "2ND QTR"
    elif "3RD QTR" in extracted_text.upper():
        global_quarter_info = "3RD QTR"
    elif "4TH QTR" in extracted_text.upper():
        global_quarter_info = "4TH QTR"

    shorthand_mapping = {
        "To Score": "Points",
        "REB": "Rebounds",
        "AST": "Assists",
        "PTS + REB": "PTS + REB",
        "REB + AST": "REB + AST",
        "MADE THREES": "Made Threes",
        "PTS": "Points",
        "YDS": "Yards",
        "TD": "Touchdowns",
        "REC": "Receptions",
    }

    for line in lines:
        line = line.strip()
        line = re.sub(r'^[^A-Za-z]*', '', line)
        line = re.sub(r'\s+', ' ', line)
        line = line.strip()

        if "Same Game Parlay" in line:
            continue


        combine_match = players_combine_pattern.search(line)
        if combine_match:
            bets.append(combine_match.group(0).strip().title())
            continue

        home_run_match = home_run_pattern.search(line)
        if home_run_match:
            bets.append(f"{home_run_match.group(1).strip().title()} To Hit A Home Run")
            continue

        match = bet_pattern.search(line)
        if match:
            player = match.group('player').strip().title()
            action = match.group('action').strip()
            value = match.group('value')
            bet_type = match.group('bet_type').strip().lower() if match.group('bet_type') else ''

            if "TOTAL BASES" in line.upper():
                formatted_bet = f"{player} {action} {value}+ Total Bases"
                formatted_bet = formatted_bet.replace("None+", "")
                formatted_bet = re.sub(r'\s+', ' ', formatted_bet)
                bets.append(formatted_bet.strip())
                continue

            quarter_match = quarter_pattern.search(line)
            quarter_info = f"{quarter_match.group(1)}{quarter_match.group(2)} QTR" if quarter_match else global_quarter_info

            yard_type_match = yard_type_pattern.search(line)
            if yard_type_match:
                bet_type = f"{yard_type_match.group(1).capitalize()} Yards"
            elif "RUSHING" in line.upper():
                bet_type = "Rushing Yards"
            elif "RECEIVING" in line.upper() or player in ["D.K. Metcalf", "Brandon Aiyuk", "Jauan Jennings"]:
                bet_type = "Receiving Yards"
            elif "PASSING" in line.upper() or player in ["Brock Purdy", "Geno Smith"]:
                bet_type = "Passing Yards"

            if "strikeouts" in line.lower():
                bet_type = "Strikeouts"

            if "to record a hit" in line.lower():
                formatted_bet = f"{player} To Record A Hit"
                bets.append(formatted_bet)
                continue

            if bet_type.lower() in ["points", "rebounds", "assists", "made threes", "strikeouts"]:
                bet_type = bet_type.title()
            elif "yards" in bet_type.lower():
                bet_type = bet_type.replace("yards", "Yards")

            if action.lower() == "over" and (value == "0.5" or value == "0"):
                formatted_bet = f"{player} Over 0.5 {quarter_info} {bet_type}".strip()
            else:
                if action.lower() in ["to score", "to record"]:
                    formatted_bet = f"{player} {action} {value}+ {quarter_info} {bet_type}".strip()
                elif action.lower() == "over" and value:
                    formatted_bet = f"{player} Over {value} {quarter_info} {bet_type}".strip()
                elif action.lower() == "under" and value:
                    formatted_bet = f"{player} Under {value} {quarter_info} {bet_type}".strip()
                elif action.endswith('+') or action.endswith('*'):
                    formatted_bet = f"{player} {action.replace('*', '+')} {quarter_info} {bet_type}".strip()
                elif value:
                    formatted_bet = f"{player} {value}+ {quarter_info} {bet_type}".strip()
                else:
                    formatted_bet = f"{player} {action} {quarter_info} {bet_type}".strip()

            formatted_bet = ' '.join(formatted_bet.split())
            formatted_bet = formatted_bet.replace("Ga Geno Smith", "Geno Smith")
            formatted_bet = formatted_bet.replace("Brandon Alyuk", "Brandon Aiyuk")
            formatted_bet = formatted_bet.replace("Ss ", "")

            if formatted_bet:
                bets.append(formatted_bet)

    bets = [bet for bet in bets if not bet.lower().endswith(('yankees', 'angels')) and not bet.lower().startswith(('v', 'yoshinobu yamamoto -'))]

    return bets

def copy_to_clipboard(all_bets):
    formatted_bets = []
    current_bet = []
    for bet in all_bets:
        if bet.startswith("## BET"):
            if current_bet:
                formatted_bets.append("\n".join(current_bet))
                current_bet = []
        current_bet.append(bet)
    
    if current_bet:
        formatted_bets.append("\n".join(current_bet))
    
    final_output = "\n\n".join(formatted_bets)
    pyperclip.copy(final_output)
    print(f"Copied to clipboard:\n{final_output}")

def main():
    image_directory = r'C:\Users\menab\Desktop\new-extractor\images'
    image_paths = [os.path.join(image_directory, f) for f in os.listdir(image_directory) if f.lower().endswith(('png', 'jpg', 'jpeg'))]

    if not image_paths:
        print(f"No image files found in directory: {image_directory}")
        return

    all_bets = []
    bet_number = 1

    for image_path in image_paths:
        print(f"\nProcessing {image_path}...")
        try:
            extracted_text = extract_bets_from_image(image_path)
            if not extracted_text.strip():
                print(f"No text extracted from {image_path}")
                continue

            print("Extracted text:")
            print(extracted_text)

            preprocessed_text = preprocess_extracted_text(extracted_text)
            print("\nPreprocessed text:")
            print(preprocessed_text)

            bets = parse_and_format_bets(preprocessed_text)
            print("\nParsed bets:")
            print(bets)

            if bets:
                all_bets.append(f"## BET {bet_number}")
                all_bets.extend(bets)
                bet_number += 1
            else:
                print(f"No bets found in {image_path}")

        except Exception as e:
            print(f"Error processing {image_path}: {str(e)}")

    if all_bets:
        copy_to_clipboard(all_bets)
    else:
        print("\nNo bets found in any of the images.")

if __name__ == "__main__":
    main()
