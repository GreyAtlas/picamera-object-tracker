# Object Tracker

A simple object tracking aplication intended to run on a raspberry pi. 

Object detection and tracking are implemented using the OpenCV library.

Currently uses Haar Cascades or Background subtraction for object detection and CSRT, MOSSE or KCF for object tracking.

# Usage

It can be built and installed as a python module: 
- ```python -m build```
- ```pip install ./dist/object_tracker{version}```
- ```python -m object_tracker``` 

Starting up the application will load default configuration values. They can be configured with a configuration file located either in ```/etc/object_tracker/config.ini``` or provided via a ```CONFIG_PATH``` enviroment variable

# Issues

My current raspberry pi is the first generation Zero W, which is very outdated and underpowered. As such i wasn't able to test this application on real hardware and wasn't able to properly implement Picamera2 features. 

The CSRT tracker implementation in OpenCV is very performance intensive and runs slowly even on my desktop. Additional preprocessing, like using a resized frame, might be needed.