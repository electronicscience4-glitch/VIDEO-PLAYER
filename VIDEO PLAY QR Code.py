#!/usr/bin/env python3
# تاقیکردنەوەی بەکاردانی کلیلبۆرد

import os
import subprocess
import threading
from pathlib import Path

class TestQRPlayer:
    def __init__(self):
        self.current_process = None
        self.videos_dir = Path("videos")
        self.videos_dir.mkdir(exist_ok=True)
    
    def list_videos(self):
        """پیشاندانی ڤیدیۆ بەردەستەکان"""
        videos = list(self.videos_dir.glob("*.mp4"))
        videos.extend(self.videos_dir.glob("*.avi"))
        videos.extend(self.videos_dir.glob("*.mov"))
        
        if not videos:
            print("هیچ ڤیدیۆیەک نەدۆزرایەوە لە فۆڵدەری videos/")
            return []
        
        print("ڤیدیۆ بەردەستەکان:")
        for i, video in enumerate(videos, 1):
            print(f"{i}. {video.name}")
        
        return videos
    
    def play_video(self, video_path):
        """لێدانی ڤیدیۆ"""
        self.stop_video()
        
        print(f"لێدانی: {video_path.name}")
        
        try:
            cmd = ['omxplayer', '-o', 'hdmi', str(video_path)]
            self.current_process = subprocess.Popen(cmd)
            
            threading.Thread(target=self.monitor_process, daemon=True).start()
            
        except Exception as e:
            print(f"هەڵە: {e}")
    
    def monitor_process(self):
        """چاودێریکردنی پرۆسێس"""
        if self.current_process:
            self.current_process.wait()
            self.current_process = None
            print("ڤیدیۆ تەواوبوو")
    
    def stop_video(self):
        """وەستاندنی ڤیدیۆ"""
        if self.current_process:
            self.current_process.terminate()
            self.current_process = None
    
    def run(self):
        """ڕانکردنی تاقیکردنەوە"""
        print("تاقیکردنەوەی QR ڤیدیۆ پلەیەر")
        print("بەکاردانی ژمارە بۆ هەڵبژاردنی ڤیدیۆ")
        print("فشاری 's' بۆ وەستاندن")
        print("فشاری 'q' بۆ کۆتایی")
        
        while True:
            videos = self.list_videos()
            
            if not videos:
                input("تکایە ڤیدیۆیەک دابنێ و Enter لێبدە...")
                continue
            
            choice = input("\nژمارەی ڤیدیۆ (یان 'q' بۆ کۆتایی): ")
            
            if choice.lower() == 'q':
                break
            elif choice.lower() == 's':
                self.stop_video()
            elif choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(videos):
                    self.play_video(videos[idx])
                else:
                    print("ژمارەی نادروست!")
            
            time.sleep(0.5)
        
        self.stop_video()
        print("کۆتایی")

if __name__ == "__main__":
    import time
    player = TestQRPlayer()
    player.run()