# Translate a local file to Spanish
python lang_converter.py words.txt spanish

# Translate from URL to French
python lang_converter.py https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/big.txt french -o french_words.txt

# List supported languages
python lang_converter.py --list-languages
