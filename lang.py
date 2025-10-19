import requests
from googletrans import Translator
import time
import os
from urllib.parse import urlparse
import argparse

class TextFileTranslator:
    def __init__(self):
        self.translator = Translator()
        self.supported_languages = {
            'spanish': 'es', 'english': 'en', 'french': 'fr', 'german': 'de',
            'italian': 'it', 'portuguese': 'pt', 'russian': 'ru', 'chinese': 'zh-cn',
            'japanese': 'ja', 'korean': 'ko', 'arabic': 'ar', 'hindi': 'hi',
            'dutch': 'nl', 'greek': 'el', 'turkish': 'tr', 'polish': 'pl',
            'swedish': 'sv', 'danish': 'da', 'norwegian': 'no', 'finnish': 'fi',
            'vietnamese': 'vi', 'thai': 'th', 'hebrew': 'he', 'indonesian': 'id'
        }
    
    def get_content(self, source):
        """
        Get content from either a URL or local file path
        """
        # Check if source is a URL
        if source.startswith(('http://', 'https://')):
            print(f"Downloading file from URL: {source}")
            return self.download_file_from_url(source)
        else:
            # Treat as local file path
            print(f"Reading local file: {source}")
            return self.read_local_file(source)
    
    def download_file_from_url(self, url):
        """Download text file from URL"""
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            print("File downloaded successfully")
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Error downloading file from URL: {e}")
            return None
    
    def read_local_file(self, file_path):
        """Read text file from local path"""
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                print(f"File not found: {file_path}")
                return None
            
            # Check if it's a file (not directory)
            if not os.path.isfile(file_path):
                print(f"Path is not a file: {file_path}")
                return None
            
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                print("File read successfully")
                return content
                
        except UnicodeDecodeError:
            # Try with different encoding if UTF-8 fails
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    content = file.read()
                    print("File read successfully (latin-1 encoding)")
                    return content
            except Exception as e:
                print(f"Error reading file with latin-1 encoding: {e}")
                return None
        except Exception as e:
            print(f"Error reading file: {e}")
            return None
    
    def extract_words(self, text):
        """Extract individual words from text"""
        words = set()
        for line in text.split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):  # Skip empty lines and comments
                # Split by common delimiters and add individual words
                for word in line.split():
                    # Clean the word (remove punctuation, convert to lowercase)
                    clean_word = ''.join(char for char in word if char.isalnum() or char in ['-', '_']).lower()
                    if clean_word and len(clean_word) > 1:  # Skip single characters
                        words.add(clean_word)
        return sorted(list(words))
    
    def translate_words(self, words, target_language, batch_size=50):
        """Translate words to target language"""
        translated_words = []
        total_words = len(words)
        
        print(f"Translating {total_words} words to {target_language}...")
        
        for i in range(0, total_words, batch_size):
            batch = words[i:i + batch_size]
            
            try:
                # Translate the batch
                translations = self.translator.translate(batch, dest=target_language)
                
                for original, translation in zip(batch, translations):
                    translated_words.append(translation.text)
                
                # Progress update
                progress = min(i + batch_size, total_words)
                print(f"Progress: {progress}/{total_words} words translated")
                
                # Add delay to avoid hitting API limits
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Error translating batch {i//batch_size + 1}: {e}")
                # Add original words without translation
                for word in batch:
                    translated_words.append(f"[TRANSLATION_FAILED:{word}]")
                # Continue with next batch
        
        return translated_words
    
    def save_translations(self, translations, output_file):
        """Save only translated words to file"""
        try:
            with open(output_file, 'w', encoding='utf-8') as file:
                for translated in translations:
                    file.write(f"{translated}\n")
            print(f"Translations saved to: {output_file}")
            return True
        except Exception as e:
            print(f"Error saving file: {e}")
            return False
    
    def get_language_code(self, language_name):
        """Convert language name to language code"""
        language_name = language_name.lower().strip()
        if language_name in self.supported_languages:
            return self.supported_languages[language_name]
        else:
            # If it's already a code or not found, return as is
            return language_name
    
    def check_language_support(self, language_code):
        """Check if language is supported"""
        return language_code in self.supported_languages.values()
    
    def show_supported_languages(self):
        """Display all supported languages"""
        print("\nSupported Languages:")
        for name, code in self.supported_languages.items():
            print(f"  {name:15} -> {code}")
        print()
    
    def process_translation(self, source, target_language, output_file=None):
        """Main method to process translation"""
        
        print(f"\nStarting translation process...")
        print(f"   Source: {source}")
        print(f"   Target language: {target_language}")
        
        # Get language code
        lang_code = self.get_language_code(target_language)
        
        if not self.check_language_support(lang_code):
            print(f"Warning: Language '{target_language}' (code: {lang_code}) might not be fully supported.")
            self.show_supported_languages()
            proceed = input("Do you want to continue anyway? (y/n): ").strip().lower()
            if proceed != 'y':
                print("Translation cancelled.")
                return
        
        # Get content from source (URL or file path)
        content = self.get_content(source)
        
        if content is None:
            print("Failed to read the source. Please check the URL or file path.")
            return
        
        if not content.strip():
            print("The source file appears to be empty.")
            return
        
        # Extract words
        words = self.extract_words(content)
        print(f"Found {len(words)} unique words to translate.")
        
        if not words:
            print("No words found to translate.")
            return
        
        # Ask for confirmation if many words
        if len(words) > 1000:
            print(f"This will translate {len(words)} words, which may take a while.")
            confirm = input("Continue? (y/n): ").strip().lower()
            if confirm != 'y':
                print("Translation cancelled.")
                return
        
        # Translate words
        translations = self.translate_words(words, lang_code)
        
        # Generate output filename if not provided
        if output_file is None:
            if source.startswith(('http://', 'https://')):
                parsed_url = urlparse(source)
                base_name = os.path.basename(parsed_url.path) or "translated_words"
            else:
                base_name = os.path.splitext(os.path.basename(source))[0]
            output_file = f"{base_name}_{target_language}.txt"
        
        # Save translations
        success = self.save_translations(translations, output_file)
        
        if success:
            # Print sample translations
            print("\nSample translations:")
            for i, translated in enumerate(translations[:10]):
                print(f"   {translated}")
            
            if len(translations) > 10:
                print(f"   ... and {len(translations) - 10} more")
            
            print(f"\nTranslation completed successfully!")
            print(f"   Total words translated: {len(translations)}")
            print(f"   Output file: {output_file}")
        else:
            print("Translation failed to save.")

def main():
    """Command line interface"""
    parser = argparse.ArgumentParser(
        description='Translate words from text file or URL to another language',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python lang_converter.py words.txt spanish
  python lang_converter.py https://example.com/words.txt french -o french_words.txt
  python lang_converter.py dictionary.txt ja --output japanese_translations.txt
        '''
    )
    
    parser.add_argument('source', help='URL or local file path')
    parser.add_argument('language', help='Target language (e.g., spanish, french, es, fr)')
    parser.add_argument('-o', '--output', help='Output file name')
    parser.add_argument('-l', '--list-languages', action='store_true', 
                       help='List all supported languages and exit')
    
    args = parser.parse_args()
    
    translator = TextFileTranslator()
    
    if args.list_languages:
        translator.show_supported_languages()
        return
    
    translator.process_translation(args.source, args.language, args.output)

if __name__ == "__main__":
    # If no command line arguments, run in interactive mode
    import sys
    if len(sys.argv) == 1:
        print("Text File Translator")
        print("=" * 40)
        
        translator = TextFileTranslator()
        
        # Get source from user
        source = input("\nEnter file path or URL: ").strip()
        if not source:
            print("No source provided. Exiting.")
            sys.exit(1)
        
        # Get target language
        target_lang = input("Enter target language: ").strip()
        if not target_lang:
            print("No target language provided. Exiting.")
            sys.exit(1)
        
        # Get output file (optional)
        output_file = input("Enter output file name (optional, press Enter for auto-generate): ").strip()
        if not output_file:
            output_file = None
        
        translator.process_translation(source, target_lang, output_file)
    else:
        # Run command line interface
        main()
