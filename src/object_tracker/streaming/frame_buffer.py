class FrameBuffer:
  def __init__(self):
    self.current_frame = None

  def write_frame(self, frame):
      self.current_frame = frame.copy()

  def get_latest_frame(self):
      if self.current_frame is not None:
        return self.current_frame.copy()
      return None