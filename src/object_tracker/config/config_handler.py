import configparser
from dataclasses import dataclass
import logging
import os


@dataclass
class CameraConfig:
  width: int = 640
  height: int = 480
  framerate: int = 30
  camera_backend: str = "opencv" #opencv, picamera2
  device_id: int = 0
  camera_source: str = "device" #internet, device
  camera_ip: str = ""

@dataclass
class StreamingConfig:
    port: int = 8080
    host: str = "0.0.0.0"
    quality: int = 80

@dataclass
class TrackingConfig:
    tracking_method: str = "CSRT"
    max_trackers: int = 3

@dataclass
class DetectingConfig:
    detection_method: str = "haar" #"background_subtraction"
    min_detection_size: int = 30

class Config:
  def __init__(self, config_path: str = None):
    self.logger = logging.getLogger(__name__)
    self.config_path = config_path or os.getenv(
      'CONFIG_PATH', 
      '/etc/object-tracker/config.ini'
    )
    config = configparser.ConfigParser()

    if os.path.exists(self.config_path):
      try:
        config.read(self.config_path)
        self.logger.info(f"Loaded config from {self.config_path}")
      except Exception as e:
        self.logger.error(f"Error reading config: {e}")
    
    self.camera_config = CameraConfig(
      width=config.getint('camera','width', fallback=CameraConfig.width),
      height=config.getint('camera','height', fallback=CameraConfig.height),
      framerate=config.getint('camera', 'framerate', fallback=CameraConfig.framerate),
      camera_backend=config.get('camera','camera_backend',fallback=CameraConfig.camera_backend),
      device_id=config.getint('camera', 'device_id', fallback=CameraConfig.device_id),
      camera_source=config.get('camera', 'camera_source', fallback=CameraConfig.camera_source),
      camera_ip=config.get('camera','camera_ip', fallback=CameraConfig.camera_ip)
    )

    self.streaming = StreamingConfig(
      port=config.getint('streaming','port',fallback=StreamingConfig.port),
      host=config.get('streaming', 'host', fallback=StreamingConfig.host),
      quality=config.getint('streaming','quality',fallback=StreamingConfig.quality)
    )
    self.tracking = TrackingConfig(
      tracking_method=config.get('tracking', 'tracking_method', fallback=TrackingConfig.tracking_method),
      max_trackers=config.getint('tracking', 'max_trackers', fallback= TrackingConfig.max_trackers)
    )
    self.detecting = DetectingConfig(
      detection_method=config.get('detection', 'detection_method', fallback= DetectingConfig.detection_method),
      min_detection_size=config.getint('detection', 'min_detection_size', fallback=DetectingConfig.min_detection_size)
    )
