#!/usr/bin/env python3
# تاقیکردنەوەی بەکاردانی کلیلبۆرد بۆ 9 ڤیدیۆ پلەیەر

import os
import subprocess
import threading
from pathlib import Path

class KeyboardVideoPlayer:
    def __init__(self):
        self.video_paths = {}
        self.current_process = None
        self.load_videos()
    
    def load_videos(self):
        video_dir = Path("videos")
        for i in range(1, 10):
            for ext in ['.mp4', '.avi', '.mov']:
                video_file = video_dir / f"video{i}{ext}"
                if video_file.exists():
                    self.video_paths[str(i)] = str(video_file)
                    break
    
    def play_video(self, video_num):
        if video_num not in self.video_paths:
            print(f"ڤیدیۆی {video_num} بوونی نییە!")
            return
        
        self.stop_video()
        
        print(f"لێدانی ڤیدیۆی {video_num}")
        
        try:
            cmd = ['omxplayer', '-o', 'hdmi', self.video_paths[video_num]]
            self.current_process = subprocess.Popen(cmd)
            
            # چاودێریکردنی پرۆسێس
            threading.Thread(target=self.monitor_process, daemon=True).start()
            
        except Exception as e:
            print(f"هەڵە: {e}")
    
    def monitor_process(self):
        if self.current_process:
            self.current_process.wait()
            self.current_process = None
    
    def stop_video(self):
        if self.current_process:
            self.current_process.terminate()
            self.current_process = None
    
    def run(self):
        print("تاقیکردنەوەی 9-ڤیدیۆ پلەیەر")
        print("فشاری 1-9: لێدانی ڤیدیۆ")
        print("فشاری s: وەستاندن")
        print("فشاری q: کۆتایی")
        
        while True:
            key = input(">>> ")
            
            if key in ['1', '2', '3', '4', '5', '6', '7', '8', '9']:
                self.play_video(key)
            elif key.lower() == 's':
                self.stop_video()
            elif key.lower() == 'q':
                self.stop_video()
                break

if __name__ == "__main__":
    player = KeyboardVideoPlayer()
    player.run()