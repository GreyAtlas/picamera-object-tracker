import logging
from typing import List

import cv2
import numpy as np

from object_tracker.common.dataclasses.bounding_box import BoundingBox
from object_tracker.config.config_handler import DetectingConfig

class ObjectDetector:
  def __init__(self, config: DetectingConfig):
    self.config = config
    self.detector = None
    self.class_names = []
    self.logger = logging.getLogger(__name__)
    self.detection_frame_count = 0
    self._initialize_detector()
  
  def _initialize_detector(self):
    method = self.config.detection_method.lower()
    
    if method == "haar":
      self._initialize_haar()
    elif method == "background_subtraction":
      self._initialize_background_subtractor()
    else:
      self.logger.error(f"Detection method '{method}' not available")

  def _initialize_haar(self):
    try:
      cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
      self.detector = cv2.CascadeClassifier(cascade_path)
      self.class_names = ['face']
      
      self.logger.info("Haar cascade detector initialized")
      
    except Exception as e:
      self.logger.error(f"Failed to initialize Haar detector: {e}")
      self.config.detection_method = "manual"
  
  def _initialize_background_subtractor(self):
    try:
      self.detector = cv2.createBackgroundSubtractorMOG2()
      self.class_names = ['moving_object']
      
      self.logger.info("Background subtractor initialized")
      
    except Exception as e:
      self.logger.error(f"Failed to initialize background subtractor: {e}")
      self.config.detection_method = "manual"
  
  def detect_objects(self, frame: np.ndarray) -> List[BoundingBox]:

    if(self.detection_frame_count == 30):
      self.detection_frame_count = 0
    else:
      self.detection_frame_count += 1
      return []
    
    
    method = self.config.detection_method.lower()
    
    try:
      if method == "haar":
        return self._detect_haar(frame)
      elif method == "background_subtraction":
        return self._detect_background_subtraction(frame)
    except Exception as e:
      self.logger.error(f"Detection failed: {e}")
    
    return []

  
  def _detect_haar(self, frame: np.ndarray) -> List['BoundingBox']:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = self.detector.detectMultiScale(gray, 1.3, 5)
    
    detections = []
    for (x, y, w, h) in faces:
      if w >= self.config.min_detection_size and h >= self.config.min_detection_size:
        bbox = BoundingBox(
          x=x, y=y, width=w, height=h, class_id=0, class_name="face"
        )
        detections.append(bbox)
  
    return detections
  
  def _detect_background_subtraction(self, frame: np.ndarray) -> List['BoundingBox']:
    fg_mask = self.detector.apply(frame)

    _ , treshold = cv2.threshold(fg_mask, 120, 255,cv2.THRESH_BINARY)
    
    dilated = cv2.dilate(treshold,cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3)),iterations = 2)
    
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detections = []
    for contour in contours:
      area = cv2.contourArea(contour)
      if area > self.config.min_detection_size: 
        x, y, w, h = cv2.boundingRect(contour)
        if w >= self.config.min_detection_size and h >= self.config.min_detection_size:
          bbox = BoundingBox(
            x=x, y=y, width=w, height=h, class_id=0, class_name="moving_object"
          )
          detections.append(bbox)

    return detections
