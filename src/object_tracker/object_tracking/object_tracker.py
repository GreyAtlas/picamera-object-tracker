
import logging
import time

import cv2
import numpy as np

from object_tracker.object_detection.object_detector import BoundingBox

class ObjectTracker:
  def __init__(self, tracker_id: int, bbox: BoundingBox, tracker_type: str = "CSRT"):
    self.tracker_id = tracker_id
    self.bbox = bbox
    self.tracker_type = tracker_type
    self.tracker = None
    self.last_update = time.time()
    self.lost_frames = 0
    self.max_lost_frames = 5
    self.missed_detections = 0
    self.max_missed_detections = 3
    self.active = False
    
    if tracker_type.upper() == "CSRT":
        self.tracker = cv2.legacy.TrackerCSRT_create()
    elif tracker_type.upper() == "KCF":
        self.tracker = cv2.legacy.TrackerKCF_create()
    elif tracker_type.upper() == "MOSSE":
        self.tracker = cv2.legacy.TrackerMOSSE_create()
    else:
        raise ValueError(f"Unsupported tracker type: {tracker_type}")

  def initialize(self, frame: np.ndarray) -> bool:
    try:
      bbox_tuple = (self.bbox.x, self.bbox.y, self.bbox.width, self.bbox.height)
      success = self.tracker.init(frame, bbox_tuple)
      self.active = success
      return success
    except Exception as e:
      logging.error(f"Failed to initialize tracker {self.tracker_id}: {e}")
      return False
  
  def update(self, frame: np.ndarray) -> bool:
    if self.missed_detections >= self.max_missed_detections:
      self.active = False

    if not self.active:
      return False

    try:
      success, bbox_tuple = self.tracker.update(frame)
      if success:
        self.bbox.x = int(bbox_tuple[0])
        self.bbox.y = int(bbox_tuple[1])
        self.bbox.width = int(bbox_tuple[2])
        self.bbox.height = int(bbox_tuple[3])
        self.last_update = time.time()
        self.lost_frames = 0
        return True
      else:
        self.lost_frames += 1
        if self.lost_frames > self.max_lost_frames:
          self.active = False
        return False
    except Exception as e:
      logging.error(f"Tracker {self.tracker_id} update failed: {e}")
      self.active = False
      return False
