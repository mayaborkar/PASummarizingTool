import os
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
# No API keys needed for rule-based summarization

PALO_ALTO_CHANNEL_ID = 'UC-j1sS-c6up6UvSzDNOHhHw'

UPLOAD_FOLDER = 'downloads'
TRANSCRIPTS_FOLDER = 'transcripts'
SUMMARIES_FOLDER = 'summaries'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TRANSCRIPTS_FOLDER, exist_ok=True)
os.makedirs(SUMMARIES_FOLDER, exist_ok=True)