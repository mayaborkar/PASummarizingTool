# Palo Alto Meeting Summarizer

An AI-powered application that automatically downloads, transcribes, and summarizes Palo Alto City Council meeting videos from YouTube.

## Features

- **Automatic Video Processing**: Downloads meeting videos from Palo Alto's YouTube channel
- **AI Transcription**: Uses OpenAI Whisper for accurate speech-to-text conversion
- **Intelligent Summarization**: Creates comprehensive meeting summaries using GPT-3.5
- **Web Interface**: Easy-to-use web application for browsing and searching summaries
- **Search Functionality**: Find specific topics, decisions, or discussions across all meetings

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API Keys**:
   - Copy `.env.example` to `.env`
   - Add your YouTube Data API key
   - Add your OpenAI API key

   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **API Key Setup**:
   - **YouTube API**: Get from [Google Cloud Console](https://console.cloud.google.com/)
   - **OpenAI API**: Get from [OpenAI Platform](https://platform.openai.com/)

## Usage

1. **Start the Application**:
   ```bash
   python app.py
   ```

2. **Access the Web Interface**:
   - Open http://localhost:5000 in your browser
   - View recent meeting summaries on the home page
   - Process new meetings from the "Recent Meetings" page
   - Search through existing summaries

## How It Works

1. **Video Discovery**: Fetches recent meeting videos from Palo Alto's YouTube channel
2. **Audio Extraction**: Downloads and extracts audio from selected videos
3. **Transcription**: Uses Whisper AI to convert speech to text with timestamps
4. **Summarization**: Creates structured summaries focusing on:
   - Key decisions and votes
   - Agenda items discussed
   - Public comments
   - Action items and next steps
5. **Web Display**: Presents summaries in an easy-to-navigate interface

## File Structure

```
SummarizeTool/
├── app.py                 # Flask web application
├── youtube_fetcher.py     # YouTube video handling
├── transcriber.py         # Audio transcription with Whisper
├── summarizer.py          # AI-powered summarization
├── config.py              # Configuration and setup
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── meetings.html
│   ├── summary.html
│   └── search.html
├── downloads/            # Temporary audio files
├── transcripts/          # Meeting transcripts (JSON)
└── summaries/           # Meeting summaries (JSON)
```

## API Endpoints

- `GET /` - Home page with recent summaries
- `GET /meetings` - Available YouTube videos
- `GET /summary/<video_id>` - View specific meeting summary
- `GET /process_video/<video_id>` - Process a new video
- `GET /search` - Search interface
- `GET /api/videos` - JSON list of recent videos
- `GET /api/summaries` - JSON list of all summaries
- `GET /api/search?q=term` - JSON search results

## Requirements

- Python 3.8+
- YouTube Data API v3 key
- OpenAI API key
- FFmpeg (for audio processing)

## Notes

- Processing a full meeting video can take several minutes
- Audio files are automatically deleted after processing
- Transcripts and summaries are saved locally for future access
- The application respects YouTube's terms of service and API limits