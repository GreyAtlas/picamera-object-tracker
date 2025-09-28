import logging
import cv2
import numpy as np
from typing import Optional
from object_tracker.config.config_handler import CameraConfig

try:
  from picamera2 import Picamera2
  PICAMERA2_AVAILABLE = True
except ImportError:
  PICAMERA2_AVAILABLE = False

class CameraSource:

  def __init__(self, config: CameraConfig):
    self.config = config
    self.logger = logging.getLogger(__name__)
    self._pi_camera: Optional[Picamera2] = None
    self._opencv_camera: Optional[cv2.VideoCapture] = None
    self._frame_num = 0
  
  async def initialize(self):
    if PICAMERA2_AVAILABLE and self.config.camera_backend == "picamera2":
      await self._initialize_picamera()
    else:
      await self._initialize_opencv_camera()

  async def _initialize_picamera(self):
    try:
      self._pi_camera = Picamera2(int(self.config.device_id))
      
      config = self._pi_camera.create_video_configuration(
        main={"size": (self.config.width, self.config.height)}
      )
      self._pi_camera.configure(config)
      self._pi_camera.start()
      self.logger.info("Picamera2 initialized successfully")
        
    except Exception as e:
      self.logger.error(f"Failed to initialize Picamera2: {e}")
      self.use_picamera = False

  async def _initialize_opencv_camera(self):
    try:
      if not self.config.camera_source == 'internet': 
        self._opencv_camera = cv2.VideoCapture(self.config.device_id)
      else:
        self._opencv_camera = cv2.VideoCapture(self.config.camera_ip)

      self._opencv_camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
      self._opencv_camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
      self._opencv_camera.set(cv2.CAP_PROP_FPS, self.config.framerate)
      
      if not self._opencv_camera.isOpened():
          raise Exception("Could not open camera")
      
      self.logger.info("OpenCV camera initialized successfully")
      
    except Exception as e:
      self.logger.error(f"Failed to initialize camera: {e}")
      raise
    
  async def get_frame(self) -> Optional[np.ndarray]:
    try:
      if self._pi_camera:
        frame = self._pi_camera.capture_array()
        return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    
      elif self._opencv_camera:
        ret, frame = self._opencv_camera.read()
        if ret:
          return frame
        else:
          self.logger.warning("Failed to capture frame")
          return None
    except Exception as e:
      self.logger.error(f"Error capturing frame: {e}")
      return None
    
  def shutdown(self):
    if self._pi_camera:
      self._pi_camera.stop()
      self._pi_camera.close()
    
    if self._opencv_camera:
      self._opencv_camera.release()
    
    self.logger.info("Camera cleanup complete")