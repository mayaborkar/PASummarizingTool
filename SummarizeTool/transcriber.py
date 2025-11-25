import os
import json
from datetime import datetime
from youtube_transcript_api import YouTubeTranscriptApi
from config import TRANSCRIPTS_FOLDER

class MeetingTranscriber:
    def __init__(self):
        """Initialize YouTube caption extractor"""
        pass
    
    def transcribe_audio(self, audio_file_path, video_id):
        """Extract captions from YouTube video instead of transcribing audio"""
        try:
            print(f"Extracting captions for video {video_id}...")
            
            # Try to get any available transcript
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            try:
                # Try to find English transcript (manual or auto-generated)
                transcript_obj = transcript_list.find_transcript(['en'])
                transcript = transcript_obj.fetch()
            except:
                # Fallback to any available transcript
                available_transcripts = list(transcript_list)
                if available_transcripts:
                    transcript = available_transcripts[0].fetch()
                else:
                    raise Exception("No transcripts available")
            
            # Format the transcript data
            full_text = ' '.join([entry['text'] for entry in transcript])
            
            # Format segments with timestamps
            formatted_segments = []
            for entry in transcript:
                formatted_segments.append({
                    'start': entry['start'],
                    'end': entry['start'] + entry['duration'],
                    'text': entry['text'].strip(),
                    'timestamp_formatted': self._format_timestamp(entry['start'])
                })
            
            transcript_data = {
                'video_id': video_id,
                'transcribed_at': datetime.now().isoformat(),
                'text': full_text,
                'full_text': full_text,
                'segments': formatted_segments,
                'language': 'en',
                'source': 'youtube_captions'
            }
            
            # Save transcript
            transcript_file = os.path.join(TRANSCRIPTS_FOLDER, f"{video_id}_transcript.json")
            with open(transcript_file, 'w', encoding='utf-8') as f:
                json.dump(transcript_data, f, indent=2, ensure_ascii=False)
            
            print(f"Transcript saved to {transcript_file}")
            return transcript_data
            
        except Exception as e:
            print(f"Error extracting captions for video {video_id}: {e}")
            return None
    
    def get_transcript_with_timestamps(self, audio_file_path, video_id):
        """Get transcript with detailed timestamps - same as transcribe_audio for captions"""
        return self.transcribe_audio(audio_file_path, video_id)
    
    def _format_timestamp(self, seconds):
        """Convert seconds to HH:MM:SS format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def load_transcript(self, video_id):
        """Load existing transcript from file"""
        transcript_file = os.path.join(TRANSCRIPTS_FOLDER, f"{video_id}_transcript.json")
        if os.path.exists(transcript_file):
            with open(transcript_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None