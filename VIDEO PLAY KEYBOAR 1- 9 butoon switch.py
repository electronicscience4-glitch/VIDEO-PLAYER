#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
9-بتنی ڤیدیۆ پلەیەر بۆ Raspberry Pi Zero
بەکاردێت 9 بتنی فیزیکی لەسەر GPIO بۆ کۆنترۆڵکردنی ڤیدیۆکان
"""

import os
import sys
import time
import subprocess
import threading
import RPi.GPIO as GPIO
from pathlib import Path

class GPIOPins:
    """
    ڕێکخستنی 9 پینی GPIO بۆ 9 ڤیدیۆ
    """
    def __init__(self):
        # پینەکانی GPIO بۆ هەر ڤیدیۆیەک
        # (BCM مۆد - وێنەی پینی فیزیکی دەستنیشان ناکەین)
        self.pins = {
            1: 17,   # GPIO 17 (پینی فیزیکی 11)
            2: 18,   # GPIO 18 (پینی فیزیکی 12)
            3: 27,   # GPIO 27 (پینی فیزیکی 13)
            4: 22,   # GPIO 22 (پینی فیزیکی 15)
            5: 23,   # GPIO 23 (پینی فیزیکی 16)
            6: 24,   # GPIO 24 (پینی فیزیکی 18)
            7: 25,   # GPIO 25 (پینی فیزیکی 22)
            8: 5,    # GPIO 5  (پینی فیزیکی 29)
            9: 6     # GPIO 6  (پینی فیزیکی 31)
        }
        
        # ئەم پینانە بۆ LED نمایشی بارودۆخ (ئارەزوومەندانە)
        self.led_pins = {
            'active': 26,   # GPIO 26 (پینی فیزیکی 37)
            'playing': 13   # GPIO 13 (پینی فیزیکی 33)
        }
        
        # وێنەی پینی فیزیکی بۆ ئاسانکاری لە بەستن
        self.physical_pins = {
            1: 11,   # ڤیدیۆی 1
            2: 12,   # ڤیدیۆی 2
            3: 13,   # ڤیدیۆی 3
            4: 15,   # ڤیدیۆی 4
            5: 16,   # ڤیدیۆی 5
            6: 18,   # ڤیدیۆی 6
            7: 22,   # ڤیدیۆی 7
            8: 29,   # ڤیدیۆی 8
            9: 31    # ڤیدیۆی 9
        }

class VideoPlayer:
    def __init__(self):
        self.video_paths = []
        self.current_process = None
        self.is_playing = False
        self.current_video = None
        
        # ڕێکخستنی GPIO
        self.gpio = GPIOPins()
        self.setup_gpio()
        
        # ڕێکخستنی ڤیدیۆکان
        self.load_videos()
        
    def setup_gpio(self):
        """
        ڕێکخستنی پینەکانی GPIO
        """
        try:
            # دانانی مۆدی پینەکان
            GPIO.setmode(GPIO.BCM)
            
            # ڕێکخستنی پینەکانی ڤیدیۆکان وەک INPUT بە پەڕەگرتنەوەی ناوەوە
            for pin in self.gpio.pins.values():
                GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            
            # ڕێکخستنی پینەکانی LED وەک OUTPUT
            for pin in self.gpio.led_pins.values():
                GPIO.setup(pin, GPIO.OUT)
                GPIO.output(pin, GPIO.LOW)
            
            print("GPIO بە سەرکەوتوویی ڕێکخرا")
            
        except Exception as e:
            print(f"هەڵە لە ڕێکخستنی GPIO: {e}")
            sys.exit(1)
    
    def load_videos(self):
        """
        بارکردنی ڤیدیۆکان لە فۆڵدەری videos/
        """
        video_dir = Path("videos")
        
        if not video_dir.exists():
            print("دروستکردنی فۆڵدەری videos/")
            video_dir.mkdir(exist_ok=True)
            
            # دروستکردنی فایلێکی نموونەیی
            self.create_sample_videos_list()
            
            print("تکایە 9 ڤیدیۆ دابنێ بۆ فۆڵدەری videos/")
            print("ناوی ڤیدیۆکان: video1.mp4, video2.mp4, ..., video9.mp4")
            return False
        
        # بارکردنی ڤیدیۆکان بە ڕێکخستن
        self.video_paths = {}
        for i in range(1, 10):
            video_file = video_dir / f"video{i}.mp4"
            if video_file.exists():
                self.video_paths[i] = str(video_file)
            else:
                # گەڕان بۆ جۆرەکانی تر
                for ext in ['.avi', '.mov', '.mkv', '.mpg', '.mpeg']:
                    alt_file = video_dir / f"video{i}{ext}"
                    if alt_file.exists():
                        self.video_paths[i] = str(alt_file)
                        break
        
        if len(self.video_paths) < 9:
            print(f"تەنها {len(self.video_paths)} ڤیدیۆ دۆزرایەوە. پێویستە 9 ڤیدیۆ بێت.")
            self.create_sample_videos_list()
            return False
        
        print(f"{len(self.video_paths)} ڤیدیۆ بارکرا")
        return True
    
    def create_sample_videos_list(self):
        """
        دروستکردنی لیستێکی نموونەیی بۆ ڤیدیۆکان
        """
        with open("videos_list.txt", "w") as f:
            f.write("""ڤیدیۆ پێویستەکان بۆ ئەم پڕۆژەیە:
1. video1.mp4 - ڤیدیۆی ژمارە 1
2. video2.mp4 - ڤیدیۆی ژمارە 2  
3. video3.mp4 - ڤیدیۆی ژمارە 3
4. video4.mp4 - ڤیدیۆی ژمارە 4
5. video5.mp4 - ڤیدیۆی ژمارە 5
6. video6.mp4 - ڤیدیۆی ژمارە 6
7. video7.mp4 - ڤیدیۆی ژمارە 7
8. video8.mp4 - ڤیدیۆی ژمارە 8
9. video9.mp4 - ڤیدیۆی ژمارە 9

تێبینی: ڤیدیۆکان پێویستە گونجاوبێتن بۆ Raspberry Pi Zero:
- وێنەکێشان: 480p یان 720p
- کۆدێک: H.264
- ڕێژەی فرەییم: 24-30 fps""")
    
    def play_video(self, video_number):
        """
        لێدانی ڤیدیۆیەک بە ئۆمەکسی پلەیەر
        """
        if video_number not in self.video_paths:
            print(f"ڤیدیۆی ژمارە {video_number} بوونی نییە!")
            return
        
        # وەستاندنی ڤیدیۆی پێشوو ئەگەر هەبوو
        self.stop_video()
        
        # نمایشی ڤیدیۆی نوێ
        video_path = self.video_paths[video_number]
        print(f"لێدانی ڤیدیۆی {video_number}: {os.path.basename(video_path)}")
        
        try:
            # LEDی پلەیینگ چالاککردن
            if 'playing' in self.gpio.led_pins:
                GPIO.output(self.gpio.led_pins['playing'], GPIO.HIGH)
            
            # لێدانی ڤیدیۆ بە omxplayer
            cmd = [
                'omxplayer',
                '-o', 'hdmi',
                '--no-osd',
                '--blank',
                '--aspect-mode', 'fill',
                video_path
            ]
            
            self.current_process = subprocess.Popen(
                cmd, 
                stdout=subprocess.DEVNULL, 
                stderr=subprocess.DEVNULL
            )
            
            self.is_playing = True
            self.current_video = video_number
            
            # چاوەڕوانی تەواوبوونی ڤیدیۆ
            threading.Thread(target=self.monitor_video, daemon=True).start()
            
        except Exception as e:
            print(f"هەڵە لە لێدانی ڤیدیۆ: {e}")
            self.is_playing = False
            if 'playing' in self.gpio.led_pins:
                GPIO.output(self.gpio.led_pins['playing'], GPIO.LOW)
    
    def monitor_video(self):
        """
        چاودێریکردنی پرۆسێسی ڤیدیۆ
        """
        if self.current_process:
            self.current_process.wait()
            self.is_playing = False
            self.current_video = None
            
            # LEDی پلەیینگ ناچالاککردن
            if 'playing' in self.gpio.led_pins:
                GPIO.output(self.gpio.led_pins['playing'], GPIO.LOW)
            
            print("ڤیدیۆ تەواوبوو")
    
    def stop_video(self):
        """
        وەستاندنی ڤیدیۆی ئێستا
        """
        if self.current_process:
            try:
                self.current_process.terminate()
                self.current_process.wait(timeout=2)
            except:
                try:
                    self.current_process.kill()
                except:
                    pass
            
            self.current_process = None
            self.is_playing = False
            self.current_video = None
            
            # LEDی پلەیینگ ناچالاککردن
            if 'playing' in self.gpio.led_pins:
                GPIO.output(self.gpio.led_pins['playing'], GPIO.LOW)
            
            print("ڤیدیۆ وەستاندرا")
    
    def check_buttons(self):
        """
        پشکنینی 9 بتنەکان
        """
        while True:
            try:
                for video_num, pin in self.gpio.pins.items():
                    # پشکنینی پین (چونکە پەڕەگرتنەوەی ناوەوەیە، LOW دەکات کە بوتن داگیرساوە)
                    if GPIO.input(pin) == GPIO.LOW:
                        print(f"بوتنی ڤیدیۆی {video_num} داگیرساوە!")
                        
                        # LEDی چالاکیی چالاککردن
                        if 'active' in self.gpio.led_pins:
                            GPIO.output(self.gpio.led_pins['active'], GPIO.HIGH)
                        
                        # لێدانی ڤیدیۆ
                        self.play_video(video_num)
                        
                        # چاوەڕوانی جیاکردنەوەی بوتن (دوبارە نەنوسە)
                        time.sleep(0.5)
                        
                        # LEDی چالاکیی ناچالاککردن
                        if 'active' in self.gpio.led_pins:
                            GPIO.output(self.gpio.led_pins['active'], GPIO.LOW)
                        
                        # پشووی کورت بۆ ڕێگەگرتن لە خوێندنەوەی زۆر
                        time.sleep(0.1)
                
                # پشووی کورت بۆ ڕێگەگرتن لە بارێکی زۆری CPU
                time.sleep(0.01)
                
            except KeyboardInterrupt:
                print("پشکنینی بوتنەکان وەستێنرا")
                break
            except Exception as e:
                print(f"هەڵە لە پشکنینی بوتنەکان: {e}")
                time.sleep(1)
    
    def cleanup(self):
        """
        پاککردنەوەی سەرەتاییەکان
        """
        print("پاککردنەوە...")
        self.stop_video()
        
        # ناچالاککردنی LEDەکان
        for pin in self.gpio.led_pins.values():
            GPIO.output(pin, GPIO.LOW)
        
        # پاککردنەوەی GPIO
        GPIO.cleanup()
        print("پاککردنەوەی GPIO")

def main():
    print("=" * 60)
    print("9-بتنی ڤیدیۆ پلەیەر بۆ Raspberry Pi Zero")
    print("=" * 60)
    print("بەکارهێنان:")
    print("• بوتنی 1: ڤیدیۆی 1")
    print("• بوتنی 2: ڤیدیۆی 2")
    print("• بوتنی 3: ڤیدیۆی 3")
    print("• بوتنی 4: ڤیدیۆی 4")
    print("• بوتنی 5: ڤیدیۆی 5")
    print("• بوتنی 6: ڤیدیۆی 7")
    print("• بوتنی 7: ڤیدیۆی 7")
    print("• بوتنی 8: ڤیدیۆی 8")
    print("• بوتنی 9: ڤیدیۆی 9")
    print("• فشاری Ctrl+C: وەستاندن")
    print("=" * 60)
    
    # پشکنینی کتێبخانەکان
    try:
        import RPi.GPIO
    except ImportError:
        print("کتێبخانەی RPi.GPIO دۆزرایەوە نییە")
        print("تکایە دایمڕەس بکە: sudo apt-get install python3-rpi.gpio")
        return
    
    try:
        subprocess.run(['which', 'omxplayer'], check=True, stdout=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print("omxplayer دۆزرایەوە نییە")
        print("تکایە دایمڕەس بکە: sudo apt-get install omxplayer")
        return
    
    # دروستکردنی پلەیەر
    player = VideoPlayer()
    
    # پشکنینی ڤیدیۆکان
    if not player.video_paths:
        print("تکایە 9 ڤیدیۆ دابنێ بۆ فۆڵدەری videos/")
        print("ناوی ڤیدیۆکان: video1.mp4, video2.mp4, ..., video9.mp4")
        return
    
    # نمایشی ڤیدیۆ دۆزراوەکان
    print("ڤیدیۆ دۆزراوەکان:")
    for i in range(1, 10):
        if i in player.video_paths:
            video_name = os.path.basename(player.video_paths[i])
            print(f"  بوتنی {i}: {video_name}")
    
    print("\nسیستەم ئامادەیە! تکایە بوتنەکان تاقی بکەرەوە...")
    print("فشاری Ctrl+C لێبدە بۆ وەستاندن")
    
    # چالاککردنی LEDی چالاکیی
    if 'active' in player.gpio.led_pins:
        GPIO.output(player.gpio.led_pins['active'], GPIO.HIGH)
        time.sleep(1)
        GPIO.output(player.gpio.led_pins['active'], GPIO.LOW)
    
    try:
        # دەستپێکردنی پشکنینی بوتنەکان
        player.check_buttons()
    except KeyboardInterrupt:
        print("\nبەکارهێنەر لەکۆتایی هێنا...")
    finally:
        # پاککردنەوە
        player.cleanup()
        print("پڕۆگرام کۆتایی هات")

if __name__ == "__main__":
    main()