import json
import os
import re
from datetime import datetime
from collections import Counter
from config import SUMMARIES_FOLDER
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.stem import PorterStemmer

class MeetingSummarizer:
    def __init__(self):
        """Initialize rule-based summarizer"""
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
        
        self.stop_words = set(stopwords.words('english'))
        self.stemmer = PorterStemmer()
        
        # City council meeting keywords and patterns
        self.agenda_patterns = [
            r'agenda item (\d+)',
            r'item (\d+)',
            r'motion to',
            r'second the motion',
            r'all in favor',
            r'opposed',
            r'motion carries',
            r'motion fails',
            r'public comment',
            r'call to order',
            r'meeting adjourned'
        ]
        
        self.decision_keywords = [
            'approve', 'approved', 'deny', 'denied', 'vote', 'voted',
            'motion', 'second', 'carries', 'fails', 'unanimous',
            'majority', 'resolution', 'ordinance'
        ]
        
        self.topic_keywords = {
            'budget': ['budget', 'fiscal', 'financial', 'revenue', 'expenditure', 'cost', 'funding'],
            'development': ['development', 'housing', 'construction', 'zoning', 'planning', 'building'],
            'transportation': ['traffic', 'parking', 'road', 'street', 'transportation', 'bike', 'pedestrian'],
            'environment': ['environmental', 'climate', 'sustainability', 'green', 'carbon', 'emissions'],
            'public_safety': ['police', 'fire', 'safety', 'emergency', 'security'],
            'community': ['community', 'residents', 'neighborhood', 'citizen', 'public']
        }
    
    def summarize_meeting(self, transcript_data, video_metadata=None):
        """Create a rule-based summary of a city council meeting"""
        try:
            transcript_text = transcript_data.get('full_text', transcript_data.get('text', ''))
            meeting_title = video_metadata.get('snippet', {}).get('title', 'City Council Meeting') if video_metadata else 'City Council Meeting'
            
            # Extract key information
            agenda_items = self._extract_agenda_items(transcript_text)
            decisions = self._extract_decisions(transcript_text)
            topics = self._identify_topics(transcript_text)
            public_comments = self._extract_public_comments(transcript_text)
            key_phrases = self._extract_key_phrases(transcript_text)
            
            # Create structured summary
            summary_text = self._format_summary(
                meeting_title, agenda_items, decisions, topics, 
                public_comments, key_phrases
            )
            
            summary_data = {
                'video_id': transcript_data.get('video_id'),
                'meeting_title': meeting_title,
                'summarized_at': datetime.now().isoformat(),
                'summary': summary_text,
                'original_transcript_length': len(transcript_text),
                'meeting_date': video_metadata.get('snippet', {}).get('publishedAt') if video_metadata else None,
                'summary_type': 'rule_based',
                'extracted_data': {
                    'agenda_items': agenda_items,
                    'decisions': decisions,
                    'topics': topics,
                    'public_comments': public_comments
                }
            }
            
            # Save summary
            video_id = transcript_data.get('video_id')
            summary_file = os.path.join(SUMMARIES_FOLDER, f"{video_id}_summary.json")
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary_data, f, indent=2, ensure_ascii=False)
            
            print(f"Rule-based summary saved to {summary_file}")
            return summary_data
            
        except Exception as e:
            print(f"Error creating rule-based summary: {e}")
            return None
    
    def _extract_agenda_items(self, text):
        """Extract agenda items using pattern matching"""
        agenda_items = []
        
        # Look for agenda item patterns
        for pattern in self.agenda_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Extract context around the match
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 200)
                context = text[start:end].strip()
                agenda_items.append({
                    'pattern': pattern,
                    'text': match.group(),
                    'context': context
                })
        
        return agenda_items[:10]  # Limit to top 10
    
    def _extract_decisions(self, text):
        """Extract decisions and votes using keyword matching"""
        decisions = []
        sentences = sent_tokenize(text)
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in self.decision_keywords):
                decisions.append(sentence.strip())
        
        return decisions[:15]  # Limit to top 15
    
    def _identify_topics(self, text):
        """Identify main topics discussed using keyword frequency"""
        text_lower = text.lower()
        topic_scores = {}
        
        for topic, keywords in self.topic_keywords.items():
            score = sum(text_lower.count(keyword) for keyword in keywords)
            if score > 0:
                topic_scores[topic] = score
        
        # Sort by frequency
        return dict(sorted(topic_scores.items(), key=lambda x: x[1], reverse=True))
    
    def _extract_public_comments(self, text):
        """Extract public comment sections"""
        public_comments = []
        
        # Look for public comment indicators
        comment_patterns = [
            r'public comment.*?(?=agenda|motion|item|\n\n)',
            r'citizen.*?comment.*?(?=agenda|motion|item|\n\n)',
            r'speaker.*?(?=agenda|motion|item|\n\n)'
        ]
        
        for pattern in comment_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                public_comments.append(match.group().strip())
        
        return public_comments[:5]  # Limit to top 5
    
    def _extract_key_phrases(self, text):
        """Extract key phrases using frequency analysis"""
        # Clean and tokenize
        words = word_tokenize(text.lower())
        words = [word for word in words if word.isalpha() and word not in self.stop_words]
        
        # Get most common words
        word_freq = Counter(words)
        
        # Extract noun phrases (simple approach)
        sentences = sent_tokenize(text)
        key_phrases = []
        
        for sentence in sentences[:20]:  # Look at first 20 sentences
            words_in_sent = word_tokenize(sentence.lower())
            if any(word in word_freq.most_common(20) for word in words_in_sent):
                key_phrases.append(sentence.strip())
        
        return key_phrases[:10]  # Top 10 key phrases
    
    def _format_summary(self, title, agenda_items, decisions, topics, public_comments, key_phrases):
        """Format the extracted information into a readable summary"""
        summary = f"# {title}\n\n"
        
        # Executive Summary
        summary += "## Executive Summary\n"
        if topics:
            top_topics = list(topics.keys())[:3]
            summary += f"This meeting primarily focused on {', '.join(top_topics)}. "
        
        if decisions:
            summary += f"The council made {len(decisions)} decisions during the session.\n\n"
        else:
            summary += "Meeting proceedings included discussion and procedural items.\n\n"
        
        # Key Topics
        if topics:
            summary += "## Key Topics Discussed\n"
            for topic, frequency in list(topics.items())[:5]:
                summary += f"- **{topic.replace('_', ' ').title()}**: {frequency} mentions\n"
            summary += "\n"
        
        # Decisions and Actions
        if decisions:
            summary += "## Decisions and Actions\n"
            for i, decision in enumerate(decisions[:8], 1):
                summary += f"{i}. {decision}\n"
            summary += "\n"
        
        # Agenda Items
        if agenda_items:
            summary += "## Agenda Items Identified\n"
            for item in agenda_items[:6]:
                summary += f"- {item['text']}: {item['context'][:100]}...\n"
            summary += "\n"
        
        # Public Comments
        if public_comments:
            summary += "## Public Comments\n"
            for comment in public_comments[:3]:
                summary += f"- {comment[:150]}...\n"
            summary += "\n"
        
        summary += "---\n*This summary was generated using rule-based text analysis*"
        
        return summary
    
    def create_detailed_summary(self, transcript_data, video_metadata=None):
        """Create detailed summary - same as regular for rule-based approach"""
        return self.summarize_meeting(transcript_data, video_metadata)
    
    def load_summary(self, video_id):
        """Load existing summary from file"""
        summary_file = os.path.join(SUMMARIES_FOLDER, f"{video_id}_summary.json")
        if os.path.exists(summary_file):
            with open(summary_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def get_all_summaries(self):
        """Get all available meeting summaries"""
        summaries = []
        if os.path.exists(SUMMARIES_FOLDER):
            for filename in os.listdir(SUMMARIES_FOLDER):
                if filename.endswith('_summary.json'):
                    filepath = os.path.join(SUMMARIES_FOLDER, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        summaries.append(json.load(f))
        return sorted(summaries, key=lambda x: x.get('meeting_date', ''), reverse=True)
    
    def create_basic_summary_from_metadata(self, video_metadata):
        """Create a basic summary when captions are not available"""
        try:
            if not video_metadata:
                return None
            
            snippet = video_metadata.get('snippet', {})
            video_id = video_metadata.get('id')
            meeting_title = snippet.get('title', 'Meeting')
            description = snippet.get('description', '')
            published_date = snippet.get('publishedAt', '')
            
            # Extract basic information from title and description
            summary_text = self._create_metadata_summary(meeting_title, description, published_date)
            
            summary_data = {
                'video_id': video_id,
                'meeting_title': meeting_title,
                'summarized_at': datetime.now().isoformat(),
                'summary': summary_text,
                'meeting_date': published_date,
                'summary_type': 'metadata_only',
                'note': 'This summary was created from video metadata only as captions were not available'
            }
            
            # Save summary
            summary_file = os.path.join(SUMMARIES_FOLDER, f"{video_id}_summary.json")
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary_data, f, indent=2, ensure_ascii=False)
            
            print(f"Metadata-based summary saved to {summary_file}")
            return summary_data
            
        except Exception as e:
            print(f"Error creating metadata summary: {e}")
            return None
    
    def _create_metadata_summary(self, title, description, published_date):
        """Create a summary from video metadata"""
        summary = f"# {title}\n\n"
        
        # Parse meeting type from title
        meeting_type = "Meeting"
        if "city council" in title.lower():
            meeting_type = "City Council Meeting"
        elif "planning" in title.lower():
            meeting_type = "Planning & Transportation Commission Meeting"
        elif "parks and recreation" in title.lower():
            meeting_type = "Parks and Recreation Commission Meeting"
        elif "finance" in title.lower():
            meeting_type = "Finance Committee Meeting"
        elif "historic resources" in title.lower():
            meeting_type = "Historic Resources Board Meeting"
        elif "utilities advisory" in title.lower():
            meeting_type = "Utilities Advisory Commission Meeting"
        
        summary += "## Meeting Information\n"
        summary += f"**Meeting Type:** {meeting_type}\n"
        if published_date:
            try:
                from datetime import datetime
                date_obj = datetime.fromisoformat(published_date.replace('Z', '+00:00'))
                formatted_date = date_obj.strftime('%B %d, %Y')
                summary += f"**Date:** {formatted_date}\n"
            except:
                summary += f"**Published:** {published_date[:10]}\n"
        summary += "\n"
        
        # Extract agenda items or topics from description
        if description:
            summary += "## Description\n"
            # Clean up the description
            desc_lines = description.split('\n')[:10]  # First 10 lines
            cleaned_desc = '\n'.join(line.strip() for line in desc_lines if line.strip())
            if cleaned_desc:
                summary += f"{cleaned_desc}\n\n"
        
        summary += "## Note\n"
        summary += "⚠️ **Captions were not available for this video.** "
        summary += "This summary was created from the video title and description only. "
        summary += "For detailed meeting content, please watch the video directly or check if captions become available later.\n\n"
        
        # Add topics based on title keywords
        topics_identified = []
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['budget', 'financial', 'finance']):
            topics_identified.append("Budget & Finance")
        if any(word in title_lower for word in ['planning', 'zoning', 'development']):
            topics_identified.append("Planning & Development")
        if any(word in title_lower for word in ['transportation', 'traffic', 'parking']):
            topics_identified.append("Transportation")
        if any(word in title_lower for word in ['parks', 'recreation']):
            topics_identified.append("Parks & Recreation")
        if any(word in title_lower for word in ['utilities', 'water', 'sewer']):
            topics_identified.append("Utilities")
        if any(word in title_lower for word in ['historic', 'heritage']):
            topics_identified.append("Historic Resources")
        
        if topics_identified:
            summary += "## Likely Topics\n"
            for topic in topics_identified:
                summary += f"- {topic}\n"
            summary += "\n"
        
        summary += "---\n*Summary generated from video metadata due to unavailable captions*"
        
        return summary