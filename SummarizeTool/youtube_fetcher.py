import os
import json
from googleapiclient.discovery import build
from datetime import datetime
import yt_dlp
from config import YOUTUBE_API_KEY, PALO_ALTO_CHANNEL_ID, UPLOAD_FOLDER

class YouTubeFetcher:
    def __init__(self):
        self.youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)
        
    def get_recent_meetings(self, max_results=10):
        """Fetch recent meeting videos from Palo Alto's YouTube channel"""
        try:
            request = self.youtube.search().list(
                channelId=PALO_ALTO_CHANNEL_ID,
                part='snippet',
                order='date',
                maxResults=max_results,
                type='video'
            )
            response = request.execute()
            
            videos = []
            for item in response['items']:
                video_info = {
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'],
                    'published_at': item['snippet']['publishedAt'],
                    'thumbnail': item['snippet']['thumbnails']['default']['url']
                }
                videos.append(video_info)
            
            return videos
        except Exception as e:
            print(f"Error fetching videos: {e}")
            return []
    
    def download_video_audio(self, video_id, output_path=None):
        """Download audio from a YouTube video"""
        if not output_path:
            output_path = os.path.join(UPLOAD_FOLDER, f"{video_id}.%(ext)s")
            
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_path,
            'extractaudio': True,
            'audioformat': 'mp3',
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([f'https://www.youtube.com/watch?v={video_id}'])
            return output_path.replace('%(ext)s', 'mp3')
        except Exception as e:
            print(f"Error downloading video {video_id}: {e}")
            return None
    
    def get_video_metadata(self, video_id):
        """Get detailed metadata for a specific video"""
        try:
            request = self.youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=video_id
            )
            response = request.execute()
            
            if response['items']:
                return response['items'][0]
            return None
        except Exception as e:
            print(f"Error fetching video metadata: {e}")
            return None