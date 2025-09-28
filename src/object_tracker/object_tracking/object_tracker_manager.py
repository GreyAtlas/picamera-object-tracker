import logging
from typing import List

import numpy as np
from object_tracker.config.config_handler import TrackingConfig
from object_tracker.object_detection.object_detector import BoundingBox
from object_tracker.object_tracking.object_tracker import ObjectTracker


class ObjectTrackerManager:
  def __init__(self, config: TrackingConfig):
    self.config = config
    self.trackers: List[ObjectTracker] = []
    self.next_tracker_id = 0
    self.logger =  logging.getLogger(__name__)

  def update_trackers(self, frame: np.ndarray):
    for tracker in self.trackers:
      tracker.update(frame)
  
    for tracker in self.trackers:
      if not tracker.active:
        self.trackers.remove(tracker)
        self.logger.info(f"Removed inactive tracker {tracker.tracker_id}") 

  def process_detections(self, detections: List[BoundingBox], frame):
    for detection in detections:
      overlap_found= False
      for tracker in self.trackers:
        if self._calculate_overlap(detection, tracker.bbox) > 0.5:
          tracker.missed_detections = 0
          overlap_found = True
        else:
          tracker.missed_detections += 1
          
      if not overlap_found:
        self._add_tracker_from_detection(detection, frame)

  def _calculate_overlap(self, bbox1: BoundingBox, bbox2: BoundingBox) -> float:
    x1 = max(bbox1.x, bbox2.x)
    y1 = max(bbox1.y, bbox2.y)
    x2 = min(bbox1.x + bbox1.width, bbox2.x + bbox2.width)
    y2 = min(bbox1.y + bbox1.height, bbox2.y + bbox2.height)
    
    if x2 <= x1 or y2 <= y1:
      return 0.0
    intersection_area = (x2 - x1 + 1) * (y2 - y1 + 1)
    
    bbox1_area = (bbox1.width + 1) * (bbox1.height + 1)
    bbox2_area = (bbox2.width + 1) * (bbox2.height + 1)
    return  intersection_area / float(bbox1_area + bbox2_area - intersection_area)
  
  def _add_tracker_from_detection(self, bbox: BoundingBox, frame) -> bool:

    if len(self.trackers) >= self.config.max_trackers:
      return False
    
    try:
      tracker_id = self.next_tracker_id
      self.next_tracker_id += 1
      
      tracker = ObjectTracker(
        tracker_id, bbox, self.config.tracking_method)
      
      if tracker.initialize(frame):
        bbox.tracker_id = tracker_id
        self.trackers.append(tracker)
        self.logger.info(f"Added tracker {tracker_id} for {bbox.class_name}")
        return True
      else:
        return False

    except Exception as e:
      self.logger.error(f"Error adding tracker: {e}")
      return False