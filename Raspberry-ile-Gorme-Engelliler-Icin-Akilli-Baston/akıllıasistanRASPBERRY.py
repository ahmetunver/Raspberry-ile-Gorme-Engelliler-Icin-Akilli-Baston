import cv2
import numpy as np
import time
import os
import threading
from gtts import gTTS
from pygame import mixer
from ultralytics import YOLO
from picamera2 import Picamera2

class SoundManager:
    def _init_(self):
        mixer.init()
        self.speaking = False
        self.speech_lock = threading.Lock()
        print("Ses sistemi başlatıldı.")
    
    def speak(self, text):
        """Hızlı ve basit konuşma işlemi"""
        if not text or self.speaking:
            return
        
        # Yeni thread'de çal (ana thread'i bloklamadan)
        thread = threading.Thread(target=self._speak_async, args=(text,))
        thread.daemon = True
        thread.start()
    
    def _speak_async(self, text):
        """Asenkron konuşma fonksiyonu"""
        with self.speech_lock:
            if self.speaking:
                return
            
            self.speaking = True
            print(f"Sesli komut: {text}")
            
            try:
                temp_file = f'temp_voice_{int(time.time())}.mp3'
                
                # Hızlı TTS ayarları
                tts = gTTS(text=text, lang='tr', slow=False)
                tts.save(temp_file)
                
                mixer.music.load(temp_file)
                mixer.music.play()
                
                # Sesin bitmesini bekle
                while mixer.music.get_busy():
                    time.sleep(0.1)
                    
            except Exception as e:
                print(f"Ses hatası: {e}")
                
            finally:
                try:
                    mixer.music.stop()
                    mixer.music.unload()
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                except:
                    pass
                    
                self.speaking = False

class ObjectDetector:
    def _init_(self, model_path="yolov8n.pt", confidence=0.3):
        self.model = YOLO(model_path)
        self.confidence = confidence
        
        # SADECE tanımladığınız nesneler - diğerleri filtrelenir
        self.allowed_classes_tr = {
            "person": "insan", 
            "bicycle": "bisiklet",
            "car": "araba", 
            "motorcycle": "motosiklet",
            "bus": "otobüs", 
            "truck": "kamyon", 
            "fire hydrant": "yangın musluğu",
            "bottle": "şişe",
            "chair": "sandalye",
            # YENİ EKLENEN NESNELER
            "laptop": "bilgisayar",
            "trash can": "çöp kovası",
            "garbage can": "çöp kovası",  # Alternatif isim
            "waste basket": "çöp kovası",  # Alternatif isim
            "bin": "çöp kovası",  # Alternatif isim
        }
        
        # Sadece izin verilen İngilizce sınıf isimleri
        self.allowed_classes_en = set(self.allowed_classes_tr.keys())
        
        # Tehlike seviyeleri - ŞİŞE, İNSAN, ÇÖP KOVASI, SANDALYE ÖNCELİKLERİ ARTTIRILDI
        self.danger_levels = {
            "insan": 10,  # 8'den 10'a yükseltildi
            "araba": 10,
            "bisiklet": 7,
            "otobüs": 10,
            "kamyon": 10,
            "motosiklet": 9,
            "yangın musluğu": 6,
            "şişe": 8,  # 3'ten 8'e yükseltildi
            "sandalye": 9,  # 4'ten 9'a yükseltildi
            # YENİ NESNELER İÇİN TEHLİKE SEVİYELERİ
            "bilgisayar": 2,
            "çöp kovası": 9,  # 5'ten 9'a yükseltildi
        }
        
    def detect_objects(self, frame):
        """Sadece tanımlı nesneleri tespit et"""
        results = self.model(frame, conf=self.confidence)
        
        detections = []
        for result in results:
            boxes = result.boxes.xyxy.cpu().numpy()
            confs = result.boxes.conf.cpu().numpy()
            clss = result.boxes.cls.cpu().numpy()
            
            for box, conf, cls in zip(boxes, confs, clss):
                class_name_en = self.model.names[int(cls)]
                
                # SADECE tanımlı sınıfları kabul et
                if class_name_en not in self.allowed_classes_en:
                    continue
                
                class_name_tr = self.allowed_classes_tr[class_name_en]
                x1, y1, x2, y2 = box
                
                # Alan ve konum hesapla
                area = (x2 - x1) * (y2 - y1)
                img_area = frame.shape[0] * frame.shape[1]
                rel_area = area / img_area
                
                detections.append({
                    'box': [x1, y1, x2, y2],
                    'confidence': conf,
                    'class': class_name_tr,
                    'danger': self.danger_levels.get(class_name_tr, 1),
                    'x_center': (x1 + x2) / 2,
                    'y_center': (y1 + y2) / 2,
                    'rel_area': rel_area
                })
        
        # Tehlike ve yakınlığa göre sırala
        detections.sort(key=lambda x: (x['danger'], x['rel_area']), reverse=True)
        return detections
        
    def visualize_detections(self, frame, detections):
        """Tespit edilen nesneleri görselleştir"""
        img_height, img_width = frame.shape[:2]
        annotated_frame = frame.copy()
        
        # Bölge çizgileri
        cv2.line(annotated_frame, (img_width//3, 0), (img_width//3, img_height), (255, 0, 0), 2)
        cv2.line(annotated_frame, (2*img_width//3, 0), (2*img_width//3, img_height), (255, 0, 0), 2)
        
        # Bölge etiketleri
        cv2.putText(annotated_frame, "SOL", (img_width//6-20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
        cv2.putText(annotated_frame, "ORTA", (img_width//2-25, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
        cv2.putText(annotated_frame, "SAG", (5*img_width//6-20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
        
        # Nesneleri çiz
        for detection in detections:
            x1, y1, x2, y2 = [int(coord) for coord in detection['box']]
            
            # Bölgeye göre renk
            if detection['x_center'] < img_width//3:
                color = (0, 0, 255)  # Sol - kırmızı
            elif detection['x_center'] > 2*img_width//3:
                color = (0, 255, 255)  # Sağ - sarı  
            else:
                color = (0, 255, 0)  # Orta - yeşil
                
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            
            # Yakınlık bilgisi
            if detection['rel_area'] > 0.15:
                proximity = "ÇOK YAKIN"
            elif detection['rel_area'] > 0.05:
                proximity = "YAKIN"
            else:
                proximity = "UZAK"
            
            label = f"{detection['class']}: {proximity}"
            cv2.putText(annotated_frame, label, (x1, y1-10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return annotated_frame

class NavigationAssistant:
    def _init_(self):
        self.sound_manager = SoundManager()
        self.detector = ObjectDetector()
        self.last_message = ""
        self.last_speech_time = 0
        self.message_cooldown = 1.0  # 1 saniyeye düşürüldü
        self.frame_count = 0
        self.process_every_n_frames = 1  # Her karede işlem yap
        
    def get_region_name(self, x_center, img_width):
        """Bölge adını döndür"""
        if x_center < img_width / 3:
            return "sol"
        elif x_center > 2 * img_width / 3:
            return "sağ"
        else:
            return "orta"
    
    def get_proximity_info(self, rel_area):
        """Yakınlık bilgisi"""
        if rel_area > 0.15:
            return "çok yakın", 3
        elif rel_area > 0.05:
            return "yakın", 2
        else:
            return "uzak", 1
            
    def create_guidance_message(self, detections, img_width):
        """Geliştirilmiş yönlendirme mesajı"""
        if not detections:
            return "Yol açık."
        
        # Bölgelere ayır
        regions = {"sol": [], "orta": [], "sağ": []}
        
        for detection in detections[:3]:  # En önemli 3 nesne
            region = self.get_region_name(detection['x_center'], img_width)
            proximity_text, proximity_level = self.get_proximity_info(detection['rel_area'])
            
            regions[region].append({
                "class": detection['class'],
                "proximity_text": proximity_text,
                "proximity_level": proximity_level,
                "danger": detection['danger']
            })
        
        # Mesaj oluştur
        messages = []
        
        # Acil durum - orta bölgede çok yakın tehlikeli nesne
        if regions["orta"]:
            center_obj = regions["orta"][0]
            if center_obj["proximity_level"] >= 2 and center_obj["danger"] >= 8:
                if center_obj["proximity_level"] == 3:
                    return f"DİKKAT! Önünüzde {center_obj['class']} çok yakın!"
                else:
                    return f"Önünüzde {center_obj['class']} yakın."
        
        # Normal durum - bölgeleri kontrol et
        danger_regions = []
        
        if regions["sol"] and regions["sol"][0]["proximity_level"] >= 2:
            danger_regions.append("sol")
        if regions["sağ"] and regions["sağ"][0]["proximity_level"] >= 2:
            danger_regions.append("sağ")
        if regions["orta"] and regions["orta"][0]["proximity_level"] >= 2:
            danger_regions.append("orta")
        
        # Yönlendirme mantığı
        if len(danger_regions) == 0:
            # Uzak nesneler varsa bildir
            if regions["orta"]:
                return f"İleride {regions['orta'][0]['class']} var."
            elif regions["sol"] or regions["sağ"]:
                return "Yolda nesneler var, dikkatli ilerleyin."
            else:
                return "Yol açık."
        
        elif len(danger_regions) == 1:
            # Tek tarafta tehlike
            if "sol" in danger_regions:
                return f"Sol tarafta {regions['sol'][0]['class']}, sağa yönelin."
            elif "sağ" in danger_regions:
                return f"Sağ tarafta {regions['sağ'][0]['class']}, sola yönelin."
            elif "orta" in danger_regions:
                return f"Önünüzde {regions['orta'][0]['class']}, yan taraflardan geçin."
        
        elif len(danger_regions) >= 2:
            # Çoklu tehlike
            return "Etrafınızda çok nesne var, yavaş ilerleyin."
        
        return "Dikkatli ilerleyin."
            
    def process_frame(self, frame):
        """Kare işleme - hızlandırılmış"""
        self.frame_count += 1
        
        # Convert frame format if needed
        if frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)
    
        img_height, img_width = frame.shape[:2]
        
        # Her karede nesne tespiti yap
        detections = self.detector.detect_objects(frame)
        
        # Görselleştir
        processed_frame = self.detector.visualize_detections(frame, detections)
        
        # Yönlendirme mesajı
        current_time = time.time()
        
        if current_time - self.last_speech_time > self.message_cooldown:
            guidance = self.create_guidance_message(detections, img_width)
            
            # Farklı mesaj varsa seslendir
            if guidance != self.last_message:
                self.sound_manager.speak(guidance)
                self.last_message = guidance
                self.last_speech_time = current_time
        
        # Bilgi paneli
        info_height = 100
        info_overlay = np.zeros((info_height, img_width, 3), dtype=np.uint8)
        
        cv2.putText(info_overlay, f"Nesne sayisi: {len(detections)}", 
                   (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Mesajı kısalt
        display_message = self.last_message[:60] + "..." if len(self.last_message) > 60 else self.last_message
        cv2.putText(info_overlay, f"Mesaj: {display_message}", 
                   (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        cv2.putText(info_overlay, f"FPS: {int(1.0/(time.time()-current_time+0.001))}", 
                   (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Birleştir
        result_frame = np.vstack((processed_frame, info_overlay))
        return result_frame

def setup_picamera():
    """Kamera kurulumu"""
    try:
        picam2 = Picamera2()
        config = picam2.create_preview_configuration(
            main={"size": (640, 480)}  # Daha küçük çözünürlük = daha hızlı
        )
        picam2.configure(config)
        picam2.start()
        print("Kamera başlatıldı.")
        time.sleep(1)  # Daha kısa bekleme
        return picam2
    except Exception as e:
        print(f"Kamera hatası: {e}")
        return None

def main():
    picam2 = setup_picamera()
    
    if picam2 is None:
        print("Kamera başlatılamadı!")
        return
    
    assistant = NavigationAssistant()
    assistant.sound_manager.speak("Sistem başlatıldı.")
    
    print("Başlatıldı. Çıkış: 'q', Yardım: 'h'")

    window_name = "Nesne Algılama"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    
    try:
        while True:
            frame = picam2.capture_array()
            processed_frame = assistant.process_frame(frame)
            
            cv2.imshow(window_name, processed_frame)
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('s'):
                if assistant.last_message:
                    assistant.sound_manager.speak(assistant.last_message)
            elif key == ord('h'):
                assistant.sound_manager.speak("Q çıkış, S son mesaj, H yardım")
            elif key == ord('f'):
                # Tam ekran geçişi
                prop = cv2.getWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN)
                if prop == cv2.WINDOW_FULLSCREEN:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_NORMAL)
                else:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    
    finally:
        try:
            picam2.close()
        except:
            pass
        cv2.destroyAllWindows()
        print("Program sonlandı.")

if _name_ == "_main_":
    main()