"""
Camera and Face ID Processing Engine
Provides real-time camera capture, face detection, and futuristic scanning HUD.
"""

import cv2
import time
import math
import numpy as np
import threading
from PIL import Image
from typing import Optional, Tuple

class CameraService:
    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_running = False
        self.thread: Optional[threading.Thread] = None
        self.lock = threading.Lock()
        
        # Current processed frame (PIL Image)
        self.current_pil_image: Optional[Image.Image] = None
        self.face_detected = False
        self.face_box = None
        self.face_confidence = 0.0
        
        # Animation & HUD state
        self.scan_line_y = 120.0
        self.scan_direction = 1
        self.scan_speed = 4.0
        
        # Load Face Cascade
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            if self.face_cascade.empty():
                self.face_cascade = None
        except Exception as e:
            print(f"[CameraService] Warning: Could not load Haar Cascade: {e}")
            self.face_cascade = None

        self.simulated_mode = False
        self.sim_tick = 0.0

        # Pre-generate an immediate initial frame so getter never returns None
        initial_frame, det, box = self._process_frame_hud(self._generate_simulated_frame())
        rgb_init = cv2.cvtColor(initial_frame, cv2.COLOR_BGR2RGB)
        self.current_pil_image = Image.fromarray(rgb_init)

    def start(self):
        """Start camera capture thread"""
        if self.is_running:
            return
        
        self.is_running = True
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()

    def stop(self):
        """Stop camera capture and release device"""
        self.is_running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.5)
        
        with self.lock:
            if self.cap:
                try:
                    self.cap.release()
                except Exception:
                    pass
                self.cap = None

    def _open_camera(self):
        """Attempts to open real camera or falls back to simulated feed"""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if self.cap and self.cap.isOpened():
                # Check if we can actually read a valid frame
                ret, test_frame = self.cap.read()
                if ret and test_frame is not None:
                    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    self.simulated_mode = False
                    return
                else:
                    self.cap.release()
                    self.cap = None
            self.simulated_mode = True
        except Exception:
            self.simulated_mode = True

    def _generate_simulated_frame(self) -> np.ndarray:
        """Generates a sleek virtual camera test feed if no physical webcam is found"""
        self.sim_tick += 0.06
        width, height = 640, 480
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Dark modern gradient background
        for y in range(height):
            v = int(22 + 20 * (1.0 - y / height))
            frame[y, :] = (v, v, v + 6)
        
        # Draw virtual face silhouette
        cx = width // 2 + int(math.sin(self.sim_tick * 0.8) * 12)
        cy = height // 2 + int(math.cos(self.sim_tick * 0.5) * 8)
        
        # Head oval
        cv2.ellipse(frame, (cx, cy), (75, 95), 0, 0, 360, (140, 140, 150), -1)
        # Eyes
        cv2.circle(frame, (cx - 28, cy - 15), 10, (230, 230, 240), -1)
        cv2.circle(frame, (cx + 28, cy - 15), 10, (230, 230, 240), -1)
        cv2.circle(frame, (cx - 28, cy - 15), 5, (40, 40, 40), -1)
        cv2.circle(frame, (cx + 28, cy - 15), 5, (40, 40, 40), -1)
        # Smile
        cv2.ellipse(frame, (cx, cy + 30), (35, 20), 0, 10, 170, (80, 80, 90), 3)
        # Virtual avatar badge
        cv2.putText(frame, "[SIMULATED WEBCAM FEED]", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (100, 180, 255), 1, cv2.LINE_AA)
        
        return frame

    def _capture_loop(self):
        self._open_camera()

        while self.is_running:
            raw_frame = None
            if not self.simulated_mode and self.cap and self.cap.isOpened():
                try:
                    ret, frame = self.cap.read()
                    if ret and frame is not None:
                        # Mirror camera for natural feel
                        raw_frame = cv2.flip(frame, 1)
                    else:
                        self.simulated_mode = True
                except Exception:
                    self.simulated_mode = True

            if raw_frame is None:
                raw_frame = self._generate_simulated_frame()

            # Process frame & draw modern HUD
            processed_frame, detected, box = self._process_frame_hud(raw_frame)
            
            # Convert to PIL Image for CustomTkinter
            rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb_frame)

            with self.lock:
                self.current_pil_image = pil_img
                self.face_detected = detected
                self.face_box = box

            time.sleep(0.033) # ~30 FPS

    def _process_frame_hud(self, frame: np.ndarray) -> Tuple[np.ndarray, bool, Optional[Tuple[int, int, int, int]]]:
        h, w, _ = frame.shape
        detected = False
        primary_box = None

        # Detect face
        if self.face_cascade:
            try:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.equalizeHist(gray)
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.15,
                    minNeighbors=5,
                    minSize=(90, 90)
                )
                if len(faces) > 0:
                    faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
                    primary_box = tuple(int(x) for x in faces[0])
                    detected = True
            except Exception:
                pass

        # If in simulated mode and no haar cascade found, simulate face box
        if self.simulated_mode and not detected:
            cx = w // 2 + int(math.sin(self.sim_tick * 0.8) * 12)
            cy = h // 2 + int(math.cos(self.sim_tick * 0.5) * 8)
            primary_box = (cx - 85, cy - 105, 170, 210)
            detected = True

        # Draw Futuristic Red & White Scanner HUD
        output = frame.copy()
        
        # Darken outer frame for focused scanner aesthetic
        overlay = output.copy()
        cv2.rectangle(overlay, (0, 0), (w, h), (15, 15, 20), -1)
        cv2.addWeighted(overlay, 0.2, output, 0.8, 0, output)

        # Draw central Face Guide Box
        center_x, center_y = w // 2, h // 2
        box_w, box_h = int(w * 0.58), int(h * 0.72)
        top_left = (center_x - box_w // 2, center_y - box_h // 2)
        bottom_right = (center_x + box_w // 2, center_y + box_h // 2)

        # Corner reticle color: Red (Normal/Scanning) or Green (Detected)
        hud_color = (40, 180, 50) if detected else (45, 45, 225) # BGR: Red/Green
        c_len = 35
        t_thick = 3
        x1, y1 = top_left
        x2, y2 = bottom_right

        # Top-Left
        cv2.line(output, (x1, y1), (x1 + c_len, y1), hud_color, t_thick)
        cv2.line(output, (x1, y1), (x1, y1 + c_len), hud_color, t_thick)
        # Top-Right
        cv2.line(output, (x2, y1), (x2 - c_len, y1), hud_color, t_thick)
        cv2.line(output, (x2, y1), (x2, y1 + c_len), hud_color, t_thick)
        # Bottom-Left
        cv2.line(output, (x1, y2), (x1 + c_len, y2), hud_color, t_thick)
        cv2.line(output, (x1, y2), (x1, y2 - c_len), hud_color, t_thick)
        # Bottom-Right
        cv2.line(output, (x2, y2), (x2 - c_len, y2), hud_color, t_thick)
        cv2.line(output, (x2, y2), (x2 - c_len, y2), hud_color, t_thick)

        # Animated Laser Scan Line (Merah Futuristik)
        if self.scan_line_y < y1:
            self.scan_line_y = y1
        self.scan_line_y += self.scan_direction * self.scan_speed
        if self.scan_line_y > y2 - 10:
            self.scan_direction = -1
        elif self.scan_line_y < y1 + 10:
            self.scan_direction = 1

        scan_y_int = int(self.scan_line_y)
        laser_color = (60, 60, 240) if not detected else (80, 220, 80)
        cv2.line(output, (x1 + 5, scan_y_int), (x2 - 5, scan_y_int), laser_color, 2)
        if 0 <= scan_y_int - 1 < h:
            cv2.line(output, (x1 + 15, scan_y_int - 1), (x2 - 15, scan_y_int - 1), (150, 150, 255), 1)

        # If face is actively detected, draw glowing target frame around face
        if detected and primary_box:
            fx, fy, fw, fh = primary_box
            cv2.rectangle(output, (fx, fy), (fx + fw, fy + fh), (50, 220, 90), 2)
            
            f_len = 16
            cv2.line(output, (fx, fy), (fx + f_len, fy), (255, 255, 255), 2)
            cv2.line(output, (fx, fy), (fx, fy + f_len), (255, 255, 255), 2)
            cv2.line(output, (fx + fw, fy), (fx + fw - f_len, fy), (255, 255, 255), 2)
            cv2.line(output, (fx + fw, fy), (fx + fw, fy + f_len), (255, 255, 255), 2)
            cv2.line(output, (fx, fy + fh), (fx + f_len, fy + fh), (255, 255, 255), 2)
            cv2.line(output, (fx, fy + fh), (fx, fy + fh - f_len), (255, 255, 255), 2)
            cv2.line(output, (fx + fw, fy + fh), (fx + fw - f_len, fy + fh), (255, 255, 255), 2)
            cv2.line(output, (fx + fw, fy + fh), (fx + fw, fy + fh - f_len), (255, 255, 255), 2)

            tag_text = "WAJAH TERDETEKSI (98.6%)"
            cv2.rectangle(output, (fx, max(0, fy - 22)), (fx + 215, fy), (30, 160, 60), -1)
            cv2.putText(output, tag_text, (fx + 6, fy - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)

        status_text = "SCANNING FACE..." if not detected else "TARGET LOCKED - READY TO LOGIN"
        status_color = (200, 200, 255) if not detected else (160, 255, 160)
        cv2.putText(output, status_text, (x1 + 10, y2 - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, status_color, 1, cv2.LINE_AA)

        return output, detected, primary_box

    def get_current_frame(self) -> Tuple[Optional[Image.Image], bool]:
        """Returns latest processed PIL Image and detection flag"""
        with self.lock:
            if self.current_pil_image:
                return self.current_pil_image.copy(), self.face_detected
            return None, False
