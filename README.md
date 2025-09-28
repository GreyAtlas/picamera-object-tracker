# Object Tracker

A simple object tracking aplication intended to run on a raspberry pi. 

Object detection and tracking are implemented using the OpenCV library.

Currently uses Haar Cascades or Background subtraction for object detection and CSRT, MOSSE or KCF for object tracking.

The Haar method is configured to detect faces, while the Background Subtraction method will generally detect moving objects. By default detection is run every 30 frames, and then the object is tracked with the configured tracking method. Multiple objects can be tracked at the same time.

Detections are displayed for a single frame with a blue bounding box, tracking is displayed with a green bounding box. 

# Usage

It can be built and installed as a python module: 
- ```python -m build```
- ```pip install ./dist/object_tracker{version}```
- ```python -m object_tracker``` 

Starting up the application will load default configuration values. They can be configured with a configuration file located either in ```/etc/object_tracker/config.ini``` or provided via a ```CONFIG_PATH``` enviroment variable

# Issues

My current raspberry pi is the first generation Zero W, which is very outdated and underpowered. As such i wasn't able to test this application on real hardware and wasn't able to properly implement Picamera2 features. 

The CSRT tracker implementation in OpenCV is very performance intensive and runs slowly even on my desktop. Additional preprocessing, like using a resized frame, might be needed.
