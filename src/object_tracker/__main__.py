import asyncio
import logging
import signal
import sys
import threading
from typing import List, Optional

import cv2
import numpy as np

from object_tracker.camera.camera_source import CameraSource
from object_tracker.config.config_handler import Config
from object_tracker.object_detection.object_detector import BoundingBox, ObjectDetector
from object_tracker.object_tracking.object_tracker import ObjectTracker
from object_tracker.object_tracking.object_tracker_manager import ObjectTrackerManager
from object_tracker.streaming.server import Server
from object_tracker.streaming.frame_buffer import FrameBuffer


class ObjectTrackerApp:

  def __init__(self, config: Config):
    self.config = config
    self.logger = logging.getLogger(__name__)
    self.camera: Optional[CameraSource] = None
    self.detector: Optional[ObjectDetector] = None
    self.output_frame_buffer: FrameBuffer = FrameBuffer()
    self.running = False
    self.tracker_manager: Optional[ObjectTrackerManager] = None

    self.next_tracker_id = 0
  async def start(self):
    try:
      self.logger.info("Starting Object Tracker application")
      
      self.camera = CameraSource(self.config.camera_config)
      await self.camera.initialize()
      
      self.detector = ObjectDetector(self.config.detecting)

      self.tracker_manager = ObjectTrackerManager(self.config.tracking)

      self.running = True
      self.logger.info("Object Tracker Application started successfully")
      
      await self._run_loop()
        
    except Exception as e:
      self.logger.error(f"Failed to start application: {e}")
      self.shutdown()

  def _draw_annotations(self, frame: np.ndarray, trackers: List[ObjectTracker], detections: List[BoundingBox] = None) -> np.ndarray:
    annotated_frame = frame.copy()
    if detections:
      for detection in detections:
        cv2.rectangle(
          annotated_frame,
          (detection.x, detection.y),
          (detection.x + detection.width, detection.y + detection.height),
          (255, 0, 0), 2
        )
        label = f"{detection.class_name}"
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
        cv2.rectangle(
          annotated_frame,
          (detection.x, detection.y - label_size[1] - 10),
          (detection.x + label_size[0], detection.y),
          (255, 0, 0), -1
        )
        cv2.putText(
          annotated_frame, label,
          (detection.x, detection.y - 5),
          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2
        )
    for tracker in trackers:
      if tracker.active:
        bbox = tracker.bbox
        
        cv2.rectangle(
            annotated_frame,
            (bbox.x, bbox.y),
            (bbox.x + bbox.width, bbox.y + bbox.height),
            (0, 255, 0), 3
        )
        label = f"Track {tracker.tracker_id}: {bbox.class_name}"
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        cv2.rectangle(
            annotated_frame,
            (bbox.x, bbox.y - label_size[1] - 12),
            (bbox.x + label_size[0], bbox.y),
            (0, 255, 0), -1
        )
        cv2.putText(
            annotated_frame, label,
            (bbox.x, bbox.y - 6),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
        )
        
        center_x = bbox.x + bbox.width // 2
        center_y = bbox.y + bbox.height // 2
        cv2.circle(annotated_frame, (center_x, center_y), 5, (0, 255, 0), -1)

    return annotated_frame
  
  async def _run_loop(self):
    while self.running:
      try:
        frame = await self.camera.get_frame()


        detections = self.detector.detect_objects(frame)
        if detections:
          self.logger.debug(f"Detected {len(detections)} objects")  

        self.tracker_manager.process_detections(detections,frame)
        self.tracker_manager.update_trackers(frame)
        
        frame = self._draw_annotations(frame, self.tracker_manager.trackers, detections)

        ret, buffer = cv2.imencode(".jpg", frame)

        if ret:
          self.output_frame_buffer.write_frame(buffer)

        await asyncio.sleep(0.0001)
        
      except Exception as e:
        self.logger.error(f"Error in main loop: {e}")
        await asyncio.sleep(1)

  def shutdown(self):
    self.logger.info("Shutting down video streamer...")
    self.running = False

    self.camera.shutdown()

    self.logger.info("Shutdown complete")



async def main():
  logging.basicConfig(
      level=logging.INFO, 
      format="%(asctime)s [%(levelname)s] [%(threadName)s] %(name)s: %(message)s",
  )
  logger = logging.getLogger(__name__)
  config = Config()

  object_tracker_app = ObjectTrackerApp(config)
  web_server = Server(config, object_tracker_app.output_frame_buffer)

  t = threading.Thread(target=web_server.start_server, daemon=True)
  t.start()

  try:
    await object_tracker_app.start()
  except asyncio.CancelledError:
    object_tracker_app.shutdown()
    
if __name__ == "__main__":
  asyncio.run(main())