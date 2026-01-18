"""
Clip Analyzer - Multi-dimensional video clip scoring engine.
Identifies the best clips using audio energy, content analysis, and visual analysis.
"""

import os
import tempfile
from typing import Callable, List, Dict, Any
import numpy as np


class ClipAnalyzer:
    """
    Analyzes video to find the top 3 most engaging clips.
    
    Scoring weights:
    - Audio energy: 40%
    - Content/speech analysis: 30%
    - Visual analysis: 30%
    """
    
    CLIP_DURATION = 30  # seconds
    TOP_CLIPS = 3
    
    def __init__(self):
        self.whisper_model = None
    
    def analyze(
        self,
        video_path: str,
        progress_callback: Callable[[int, str], None] = None
    ) -> List[Dict[str, Any]]:
        """
        Main analysis entry point.
        
        Args:
            video_path: Path to the video file
            progress_callback: Function to report progress (progress%, step_description)
        
        Returns:
            List of top 3 clips with scores and explanations
        """
        if progress_callback is None:
            progress_callback = lambda p, s: None
        
        # Import heavy libraries here to avoid slow startup
        from moviepy.editor import VideoFileClip
        import librosa
        
        progress_callback(5, "Loading video file...")
        
        # Load video
        video = VideoFileClip(video_path)
        duration = video.duration
        
        progress_callback(10, f"Video loaded. Duration: {duration:.1f}s")
        
        # Extract audio for analysis
        progress_callback(15, "Extracting audio...")
        audio_path = self._extract_audio(video)
        
        # Calculate number of segments
        num_segments = int(np.ceil(duration / self.CLIP_DURATION))
        segments = []
        
        for i in range(num_segments):
            start = i * self.CLIP_DURATION
            end = min((i + 1) * self.CLIP_DURATION, duration)
            segments.append((start, end))
        
        progress_callback(20, f"Analyzing {num_segments} segments...")
        
        # Analyze each segment
        segment_scores = []
        
        for idx, (start, end) in enumerate(segments):
            # Calculate progress (20% to 80% for analysis)
            prog = 20 + int((idx / num_segments) * 60)
            progress_callback(prog, f"Analyzing segment {idx + 1}/{num_segments} ({start:.0f}s - {end:.0f}s)")
            
            # Multi-dimensional analysis
            audio_score = self._analyze_audio_energy(audio_path, start, end)
            content_score, content_info = self._analyze_content(audio_path, start, end)
            visual_score = self._analyze_visual(video, start, end)
            
            # Weighted total score
            total_score = (
                0.4 * audio_score +
                0.3 * content_score +
                0.3 * visual_score
            )
            
            segment_scores.append({
                "start": start,
                "end": end,
                "audio_score": audio_score,
                "content_score": content_score,
                "visual_score": visual_score,
                "total_score": total_score,
                "content_info": content_info
            })
        
        progress_callback(85, "Ranking clips...")
        
        # Sort by total score and get top 3
        segment_scores.sort(key=lambda x: x["total_score"], reverse=True)
        top_clips = segment_scores[:self.TOP_CLIPS]
        
        progress_callback(90, "Generating explanations...")
        
        # Format results
        results = []
        for rank, clip in enumerate(top_clips, 1):
            explanation = self._generate_explanation(clip)
            results.append({
                "rank": rank,
                "start_time": self._format_time(clip["start"]),
                "end_time": self._format_time(clip["end"]),
                "start_seconds": clip["start"],
                "end_seconds": clip["end"],
                "score": round(clip["total_score"], 2),
                "explanation": explanation,
                "details": {
                    "audio_score": round(clip["audio_score"], 2),
                    "content_score": round(clip["content_score"], 2),
                    "visual_score": round(clip["visual_score"], 2)
                }
            })
        
        # Cleanup
        video.close()
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        progress_callback(100, "Analysis complete!")
        
        return results
    
    def _extract_audio(self, video) -> str:
        """Extract audio from video to a temporary file."""
        audio_path = tempfile.mktemp(suffix=".wav")
        video.audio.write_audiofile(audio_path, verbose=False, logger=None)
        return audio_path
    
    def _analyze_audio_energy(self, audio_path: str, start: float, end: float) -> float:
        """
        Analyze audio energy (RMS) for the segment.
        Higher energy often indicates exciting content.
        """
        import librosa
        
        try:
            # Load audio segment
            y, sr = librosa.load(audio_path, sr=22050, offset=start, duration=end - start)
            
            if len(y) == 0:
                return 0.0
            
            # Calculate RMS energy
            rms = librosa.feature.rms(y=y)[0]
            
            # Normalize to 0-100 scale
            mean_rms = np.mean(rms)
            # Typical RMS range is 0-0.5, scale accordingly
            score = min(100, mean_rms * 200)
            
            return score
            
        except Exception as e:
            print(f"Audio analysis error: {e}")
            return 50.0  # Default middle score
    
    def _analyze_content(self, audio_path: str, start: float, end: float) -> tuple:
        """
        Analyze speech content using Whisper transcription.
        Looks for keywords indicating important content.
        """
        try:
            from faster_whisper import WhisperModel
            
            # Load model on first use (lazy loading)
            if self.whisper_model is None:
                self.whisper_model = WhisperModel("base", device="cpu", compute_type="int8")
            
            # Transcribe segment
            segments, info = self.whisper_model.transcribe(audio_path, language=None)
            
            text = " ".join([seg.text for seg in segments]).lower()
            
            # Keyword-based scoring
            important_keywords = [
                "important", "key", "summary", "conclusion", "highlight",
                "amazing", "incredible", "wow", "best", "top",
                "重要", "关键", "总结", "精彩", "亮点", "最好", "核心"
            ]
            
            keyword_count = sum(1 for kw in important_keywords if kw in text)
            keyword_score = min(100, keyword_count * 20)
            
            # Speech density (more words = more content)
            word_count = len(text.split())
            density_score = min(100, word_count * 2)
            
            # Combined content score
            content_score = (keyword_score * 0.6 + density_score * 0.4)
            
            content_info = {
                "transcript_preview": text[:200] if text else "",
                "keyword_count": keyword_count,
                "word_count": word_count
            }
            
            return content_score, content_info
            
        except Exception as e:
            print(f"Content analysis error: {e}")
            return 50.0, {"transcript_preview": "", "keyword_count": 0, "word_count": 0}
    
    def _analyze_visual(self, video, start: float, end: float) -> float:
        """
        Analyze visual dynamics using frame difference.
        Moderate scene changes indicate engaging content.
        """
        try:
            # Sample frames from the segment
            sample_times = np.linspace(start, end, num=10)
            frames = []
            
            for t in sample_times:
                if t < video.duration:
                    frame = video.get_frame(t)
                    # Convert to grayscale and downsample for efficiency
                    gray = np.mean(frame, axis=2)
                    small = gray[::10, ::10]
                    frames.append(small)
            
            if len(frames) < 2:
                return 50.0
            
            # Calculate frame differences
            diffs = []
            for i in range(1, len(frames)):
                diff = np.mean(np.abs(frames[i] - frames[i-1]))
                diffs.append(diff)
            
            mean_diff = np.mean(diffs)
            
            # Optimal difference is moderate (not static, not chaotic)
            # Map to score: peak at middle values
            # Typical diff range: 0-50
            if mean_diff < 5:
                score = mean_diff * 10  # Static video, low score
            elif mean_diff < 20:
                score = 50 + mean_diff * 2.5  # Good range
            else:
                score = max(50, 100 - mean_diff)  # Too chaotic, reduce score
            
            return min(100, score)
            
        except Exception as e:
            print(f"Visual analysis error: {e}")
            return 50.0
    
    def _generate_explanation(self, clip: Dict) -> str:
        """Generate a human-readable explanation for why this clip was selected."""
        reasons = []
        
        # Audio explanation
        if clip["audio_score"] > 70:
            reasons.append("High audio energy indicating exciting content")
        elif clip["audio_score"] > 40:
            reasons.append("Moderate audio activity")
        
        # Content explanation
        content_info = clip.get("content_info", {})
        if content_info.get("keyword_count", 0) > 0:
            reasons.append(f"Contains {content_info['keyword_count']} important keyword(s)")
        if content_info.get("word_count", 0) > 30:
            reasons.append("Rich speech content")
        
        # Visual explanation
        if clip["visual_score"] > 70:
            reasons.append("Dynamic visual content with good pacing")
        elif clip["visual_score"] > 40:
            reasons.append("Balanced visual dynamics")
        
        if not reasons:
            reasons.append("Good overall engagement metrics")
        
        return "; ".join(reasons) + f" (Score: {clip['total_score']:.1f}/100)"
    
    def _format_time(self, seconds: float) -> str:
        """Convert seconds to HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        return f"{minutes:02d}:{secs:02d}"
