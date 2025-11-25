from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import json
from datetime import datetime
from youtube_fetcher import YouTubeFetcher
from transcriber import MeetingTranscriber
from summarizer import MeetingSummarizer

app = Flask(__name__)

youtube_fetcher = YouTubeFetcher()
transcriber = MeetingTranscriber()
summarizer = MeetingSummarizer()

@app.route('/')
def index():
    """Main page showing recent meeting summaries"""
    summaries = summarizer.get_all_summaries()
    return render_template('index.html', summaries=summaries)

@app.route('/meetings')
def meetings():
    """Page showing available YouTube videos"""
    videos = youtube_fetcher.get_recent_meetings(20)
    return render_template('meetings.html', videos=videos)

@app.route('/summary/<video_id>')
def view_summary(video_id):
    """View detailed summary for a specific meeting"""
    summary = summarizer.load_summary(video_id)
    if not summary:
        return redirect(url_for('meetings'))
    return render_template('summary.html', summary=summary)

@app.route('/process_video/<video_id>')
def process_video(video_id):
    """Process a video: download, transcribe, and summarize"""
    try:
        existing_summary = summarizer.load_summary(video_id)
        if existing_summary:
            return redirect(url_for('view_summary', video_id=video_id))
        
        video_metadata = youtube_fetcher.get_video_metadata(video_id)
        if not video_metadata:
            return jsonify({'error': 'Video not found'}), 404
        
        # Extract captions directly from YouTube (no audio download needed)
        transcript = transcriber.transcribe_audio(None, video_id)
        if not transcript:
            # Fallback: Create a basic summary from video metadata
            print(f"No captions available for {video_id}, creating basic summary from metadata")
            basic_summary = summarizer.create_basic_summary_from_metadata(video_metadata)
            if basic_summary:
                return redirect(url_for('view_summary', video_id=video_id))
            else:
                return jsonify({'error': 'No captions available for this video and unable to create basic summary'}), 500
        
        summary = summarizer.summarize_meeting(transcript, video_metadata)
        if not summary:
            return jsonify({'error': 'Failed to create summary'}), 500
        
        return redirect(url_for('view_summary', video_id=video_id))
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/videos')
def api_videos():
    """API endpoint to get recent videos"""
    videos = youtube_fetcher.get_recent_meetings()
    return jsonify(videos)

@app.route('/api/summaries')
def api_summaries():
    """API endpoint to get all summaries"""
    summaries = summarizer.get_all_summaries()
    return jsonify(summaries)

@app.route('/api/search')
def api_search():
    """API endpoint to search through summaries"""
    query = request.args.get('q', '').lower()
    summaries = summarizer.get_all_summaries()
    
    if query:
        filtered_summaries = []
        for summary in summaries:
            summary_text = summary.get('summary', '').lower()
            title = summary.get('meeting_title', '').lower()
            if query in summary_text or query in title:
                filtered_summaries.append(summary)
        return jsonify(filtered_summaries)
    
    return jsonify(summaries)

@app.route('/search')
def search():
    """Search page for finding specific meeting content"""
    query = request.args.get('q', '')
    results = []
    
    if query:
        summaries = summarizer.get_all_summaries()
        for summary in summaries:
            summary_text = summary.get('summary', '').lower()
            title = summary.get('meeting_title', '').lower()
            if query.lower() in summary_text or query.lower() in title:
                results.append(summary)
    
    return render_template('search.html', query=query, results=results)

if __name__ == '__main__':
    app.run(debug=True, port=5001)