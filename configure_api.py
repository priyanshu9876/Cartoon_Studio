from getpass import getpass
from pathlib import Path
from dotenv import set_key

if __name__ == '__main__':
    config = Path(__file__).with_name('.env')
    print('API setup | Choose 1 for Gemini or 2 for OpenAI.')
    print('The key is stored in plain text in your private .env file. Never share it.')
    name = {'1':'GEMINI_API_KEY','2':'OPENAI_API_KEY'}.get(input('Provider (1/2): ').strip())
    if not name:
        raise SystemExit('No changes made.')
    key = getpass('Paste API key and press Enter (hidden): ').strip()
    if not key or not all(c.isascii() and (c.isalnum() or c in '-_.') for c in key):
        raise SystemExit('Empty or invalid key format. Nothing saved.')
    set_key(str(config), name, key)
    print('Saved locally. Restart Studio. The first generation will check the key.')
