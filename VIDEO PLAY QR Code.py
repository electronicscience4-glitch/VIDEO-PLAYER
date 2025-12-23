#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
QR Code ڤیدیۆ پلەیەر بۆ Raspberry Pi Zero
دەتوانێت QR Code بخوێنێتەوە و ڤیدیۆیەک لەسەر HDMI لێبدات
"""

import os
import sys
import time
import subprocess
import threading
import json
from pathlib import Path
from datetime import datetime

# هەوڵبدە کتێبخانەکانی پێویست دایمڕەس بکەیت
try:
    import cv2
    from pyzbar import pyzbar
    QR_LIBRARIES_AVAILABLE = True
except ImportError:
    QR_LIBRARIES_AVAILABLE = False
    print("کتێبخانەکانی QR Code دۆزرایەوە نییە")

class QRVideoPlayer:
    def __init__(self):
        self.current_process = None
        self.is_playing = False
        self.video_database = {}
        
        # ڕێڕەوی بەڵگەنامەکان
        self.videos_dir = Path("videos")
        self.db_file = Path("video_database.json")
        
        # دروستکردنی فۆڵدەرەکان ئەگەر بوونیان نەبوو
        self.setup_directories()
        
        # بارکردنی داتابەیس
        self.load_database()
        
        # ڕێکخستنی کامێرا
        self.camera = None
        self.setup_camera()
        
    def setup_directories(self):
        """دروستکردنی فۆڵدەرە پێویستەکان"""
        self.videos_dir.mkdir(exist_ok=True)
        
        # دروستکردنی نموونەی داتابەیس ئەگەر بوونی نەبوو
        if not self.db_file.exists():
            self.create_sample_database()
    
    def create_sample_database(self):
        """دروستکردنی داتابەیسێکی نموونەیی"""
        sample_db = {
            "مەبەستەکان": "ئەمە داتابەیسێکە بۆ پەیوەستکردنی QR Code بە ڤیدیۆکانەوە",
            "ڤیدیۆکان": {
                "sample_video_1": {
                    "filename": "demo_video_1.mp4",
                    "title": "ڤیدیۆی نموونەیی ١",
                    "description": "ئەمە ڤیدیۆیەکی نموونەییە بۆ تاقیکردنەوە",
                    "qr_data": "VIDEO_001",
                    "duration": 10,
                    "created": "2024-01-01"
                },
                "sample_video_2": {
                    "filename": "demo_video_2.mp4",
                    "title": "ڤیدیۆی نموونەیی ٢",
                    "description": "ڤیدیۆیەکی دیکەی نموونەیی",
                    "qr_data": "VIDEO_002",
                    "duration": 15,
                    "created": "2024-01-01"
                }
            },
            "تێبینی": "تکایە ڤیدیۆیەکان دابنێ بۆ فۆڵدەری videos/ و داتابەیسەکە نوێ بکەرەوە"
        }
        
        with open(self.db_file, 'w', encoding='utf-8') as f:
            json.dump(sample_db, f, ensure_ascii=False, indent=2)
        
        print("داتابەیسێکی نموونەیی دروستکرا")
    
    def load_database(self):
        """بارکردنی داتابەیس لە فایل"""
        try:
            with open(self.db_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if "ڤیدیۆکان" in data:
                self.video_database = data["ڤیدیۆکان"]
                print(f"داتابەیس بارکرا: {len(self.video_database)} ڤیدیۆ")
            else:
                print("فۆرماتی داتابەیس هەڵەیە")
                
        except Exception as e:
            print(f"هەڵە لە بارکردنی داتابەیس: {e}")
            self.video_database = {}
    
    def setup_camera(self):
        """ڕێکخستنی کامێرا"""
        try:
            if not QR_LIBRARIES_AVAILABLE:
                print("کتێبخانەکانی QR Code دۆزرایەوە نییە")
                print("تکایە دایمڕەس بکە: sudo apt-get install python3-opencv python3-pip")
                print("پاشان: pip3 install pyzbar opencv-python")
                return False
            
            # هەوڵبدە کامێراکە بکەرەوە
            self.camera = cv2.VideoCapture(0)
            
            # ڕێکخستن بۆ Pi Camera
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            # پشکنینی کامێرا
            if not self.camera.isOpened():
                print("کامێرا نەکرایەوە. هەوڵبدە USB Cameraێک ببەستیت.")
                return False
            
            print("کامێرا بە سەرکەوتوویی ڕێکخرا")
            return True
            
        except Exception as e:
            print(f"هەڵە لە ڕێکخستنی کامێرا: {e}")
            return False
    
    def scan_qr_code(self):
        """
        خوێندنەوەی QR Code لە کامێرا
        """
        if self.camera is None:
            print("کامێرا بەردەست نییە")
            return None
        
        try:
            # وەرگرتنی وێنەیەک لە کامێرا
            ret, frame = self.camera.read()
            
            if not ret:
                print("نەتوانرا وێنە وەربگیرێت")
                return None
            
            # گۆڕینی بە ڕەش و سپی بۆ خوێندنەوەی باشتر
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # دۆزینەوەی QR Codeەکان
            qr_codes = pyzbar.decode(gray)
            
            for qr in qr_codes:
                # وەرگرتنی داتا
                qr_data = qr.data.decode('utf-8')
                qr_type = qr.type
                
                # وێنەی QR Code لەسەر شاشە
                (x, y, w, h) = qr.rect
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # نمایشکردنی داتا لەسەر وێنە
                text = f"{qr_type}: {qr_data}"
                cv2.putText(frame, text, (x, y - 10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                # نمایشکردنی وێنەکە لەسەر شاشە (بۆ دیباگکردن)
                cv2.imshow('QR Code Scanner', frame)
                cv2.waitKey(1)
                
                return qr_data
            
            # نمایشکردنی وێنەی کامێرا (بەبێ QR Code)
            cv2.imshow('QR Code Scanner', frame)
            cv2.waitKey(1)
            
            return None
            
        except Exception as e:
            print(f"هەڵە لە خوێندنەوەی QR Code: {e}")
            return None
    
    def find_video_by_qr(self, qr_data):
        """
        دۆزینەوەی ڤیدیۆیەک بەپێی داتای QR
        """
        for video_id, video_info in self.video_database.items():
            if video_info.get("qr_data") == qr_data:
                # پشکنینی بوونی فایلەکە
                video_path = self.videos_dir / video_info["filename"]
                if video_path.exists():
                    return str(video_path), video_info.get("title", "بێ ناو")
        
        # گەڕان لە فایلەکاندا بە ڕاستەوخۆ
        print(f"گەڕان بۆ ڤیدیۆ بە QR: {qr_data}")
        
        # ئەگەر QR کۆدیەکی ڕاستەوخۆ بۆ فایلێکە
        if qr_data.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
            video_path = self.videos_dir / qr_data
            if video_path.exists():
                return str(video_path), qr_data
        
        # ئەگەر QR ناوی فایلێکە
        for ext in ['.mp4', '.avi', '.mov', '.mkv', '.mpg', '.mpeg']:
            video_path = self.videos_dir / f"{qr_data}{ext}"
            if video_path.exists():
                return str(video_path), qr_data
        
        return None, None
    
    def play_video(self, video_path, video_title=""):
        """
        لێدانی ڤیدیۆ بەکاردانی omxplayer
        """
        # وەستاندنی ڤیدیۆی پێشوو
        self.stop_video()
        
        print(f"لێدانی ڤیدیۆ: {video_title}")
        print(f"ڕێڕەو: {video_path}")
        
        try:
            # لێدانی ڤیدیۆ بە omxplayer
            cmd = [
                'omxplayer',
                '-o', 'hdmi',          # دەنگ بۆ HDMI
                '--no-osd',            # نەنیشاندانی OSD
                '--blank',             # شاشە ڕەش بکە پێش لێدان
                '--aspect-mode', 'fill', # پڕکردنی شاشە
                video_path
            ]
            
            self.current_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            self.is_playing = True
            
            # چاودێریکردنی پرۆسێس
            threading.Thread(target=self.monitor_playback, daemon=True).start()
            
            return True
            
        except Exception as e:
            print(f"هەڵە لە لێدانی ڤیدیۆ: {e}")
            self.is_playing = False
            return False
    
    def monitor_playback(self):
        """چاودێریکردنی لێدانی ڤیدیۆ"""
        if self.current_process:
            self.current_process.wait()
            self.is_playing = False
            print("ڤیدیۆ تەواوبوو")
            
            # داخستنی پەنجەرەی کامێرا
            try:
                cv2.destroyAllWindows()
            except:
                pass
    
    def stop_video(self):
        """وەستاندنی ڤیدیۆی ئێستا"""
        if self.current_process:
            try:
                self.current_process.terminate()
                self.current_process.wait(timeout=2)
                print("ڤیدیۆ وەستاندرا")
            except:
                try:
                    self.current_process.kill()
                except:
                    pass
            
            self.current_process = None
            self.is_playing = False
    
    def scan_and_play(self):
        """
        خوێندنەوەی QR و لێدانی ڤیدیۆ
        """
        print("چالاککردنی سکەنەری QR Code...")
        print("فشاری 'q' لێبدە بۆ کۆتایی")
        
        last_qr = None
        last_scan_time = 0
        
        while True:
            # پشکنینی کلیل بۆ کۆتایی
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            # ئەگەر ڤیدیۆ لێدەدرێت، بەردەوامبوون
            if self.is_playing:
                time.sleep(0.1)
                continue
            
            # خوێندنەوەی QR Code
            qr_data = self.scan_qr_code()
            
            if qr_data:
                current_time = time.time()
                
                # ڕێگەگرتن لە خوێندنەوەی هەمان QR دووبارە لە ماوەیەکی کورتدا
                if qr_data == last_qr and (current_time - last_scan_time) < 5:
                    time.sleep(0.1)
                    continue
                
                print(f"QR Code دۆزرایەوە: {qr_data}")
                
                # دۆزینەوەی ڤیدیۆ
                video_path, video_title = self.find_video_by_qr(qr_data)
                
                if video_path:
                    # لێدانی ڤیدیۆ
                    self.play_video(video_path, video_title)
                    last_qr = qr_data
                    last_scan_time = current_time
                else:
                    print(f"هیچ ڤیدیۆیەک بۆ ئەم QR Codeە نەدۆزرایەوە: {qr_data}")
                    print("تکایە داتابەیسەکە بپشکنە یان ڤیدیۆکە دابنێ بۆ فۆڵدەری videos/")
            
            time.sleep(0.1)
    
    def cleanup(self):
        """پاککردنەوەی سەرچاوەکان"""
        print("پاککردنەوە...")
        
        # وەستاندنی ڤیدیۆ
        self.stop_video()
        
        # داخستنی کامێرا
        if self.camera:
            self.camera.release()
        
        # داخستنی پەنجەرەکانی OpenCV
        try:
            cv2.destroyAllWindows()
        except:
            pass
        
        print("سیستەم پاککرایەوە")

def check_dependencies():
    """پشکنینی کتێبخانە پێویستەکان"""
    print("پشکنینی کتێبخانەکان...")
    
    # پشکنینی omxplayer
    try:
        subprocess.run(['which', 'omxplayer'], check=True, stdout=subprocess.DEVNULL)
        print("✓ omxplayer دۆزرایەوە")
    except:
        print("✗ omxplayer دۆزرایەوە نییە")
        print("  تکایە دایمڕەس بکە: sudo apt-get install omxplayer")
        return False
    
    # پشکنینی کتێبخانەکانی Python
    dependencies = [
        ('cv2', 'opencv-python'),
        ('pyzbar', 'pyzbar')
    ]
    
    all_available = True
    
    for lib_name, pip_name in dependencies:
        try:
            __import__(lib_name)
            print(f"✓ {lib_name} دۆزرایەوە")
        except ImportError:
            print(f"✗ {lib_name} دۆزرایەوە نییە")
            print(f"  تکایە دایمڕەس بکە: pip3 install {pip_name}")
            all_available = False
    
    return all_available

def create_sample_qr_codes():
    """دروستکردنی QR Codeەکانێکی نموونەیی"""
    try:
        import qrcode
        from PIL import Image
        
        print("دروستکردنی QR Codeەکانێکی نموونەیی...")
        
        # دروستکردنی فۆڵدەری QR Codes
        qr_dir = Path("qrcodes")
        qr_dir.mkdir(exist_ok=True)
        
        # QR Codeەکانی نموونەیی
        sample_codes = {
            "VIDEO_001": "video1.mp4",
            "VIDEO_002": "video2.mp4",
            "DEMO_VIDEO": "demo.mp4",
            "TEST_VIDEO": "test_video.mp4"
        }
        
        for qr_data, filename in sample_codes.items():
            # دروستکردنی QR Code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            # دروستکردنی وێنە
            img = qr.make_image(fill_color="black", back_color="white")
            
            # پاشەکەوتکردن
            img_path = qr_dir / f"{qr_data}.png"
            img.save(img_path)
            print(f"  دروستکرا: {img_path}")
        
        print("QR Codeەکان بە سەرکەوتوویی دروستکران!")
        print("تکایە ئەم QR Codeانە چاپ بکە و تاقیان بکەرەوە")
        
    except ImportError:
        print("کتێبخانەی qrcode دۆزرایەوە نییە بۆ دروستکردنی نموونە")
        print("تکایە دایمڕەس بکە: pip3 install qrcode[pil]")

def main():
    print("=" * 60)
    print("QR Code ڤیدیۆ پلەیەر بۆ Raspberry Pi Zero")
    print("=" * 60)
    
    # پشکنینی کتێبخانەکان
    if not check_dependencies():
        print("تکایە سەرەتا کتێبخانە پێویستەکان دایمڕەس بکە.")
        return
    
    # دروستکردنی پلەیەر
    player = QRVideoPlayer()
    
    # پیشاندانی بەڵگەنامە
    print("\nبەکارهێنان:")
    print("1. کامێرا QR Codeەکە دەخوێنێتەوە")
    print("2. ڤیدیۆی پەیوەست لێدەدرێت")
    print("3. فشاری 'q' بۆ کۆتایی")
    print("4. ڤیدیۆکانی خۆت دابنێ بۆ فۆڵدەری 'videos/'")
    print("5. داتابەیسەکە لە 'video_database.json' بەڕۆژ بکەرەوە")
    
    # پیشاندانی ڤیدیۆ دۆزراوەکان
    if player.video_database:
        print(f"\n{len(player.video_database)} ڤیدیۆ لە داتابەیسەکەدا:")
        for video_id, info in player.video_database.items():
            qr_data = info.get('qr_data', 'بێ QR')
            title = info.get('title', 'بێ ناو')
            print(f"  • {qr_data}: {title}")
    
    # پرسیار بۆ دروستکردنی QR Codeەکانێکی نموونەیی
    create_samples = input("\nQR Codeەکانێکی نموونەیی دروستبکرێت؟ (بەڵێ/نەخێر): ")
    if create_samples.lower() in ['بەڵێ', 'y', 'yes', 'ب']:
        create_sample_qr_codes()
    
    print("\nدەستپێکردنی سکەنەری QR Code...")
    print("تکایە QR Codeەکە پیشانبدە بە کامێرا")
    
    try:
        # دەستپێکردنی سکەنکردن و لێدان
        player.scan_and_play()
        
    except KeyboardInterrupt:
        print("\nبەکارهێنەر لەکۆتایی هێنا...")
    except Exception as e:
        print(f"هەڵە: {e}")
    finally:
        # پاککردنەوە
        player.cleanup()
        print("پڕۆگرام کۆتایی هات")

if __name__ == "__main__":
    main()
