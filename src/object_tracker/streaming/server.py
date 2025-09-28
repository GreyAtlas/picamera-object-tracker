import asyncio
import logging
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
import uvicorn

from object_tracker.config.config_handler import Config
from object_tracker.streaming.frame_buffer import FrameBuffer

class Server:
  def __init__(self, config:Config,  output_frame_buffer: FrameBuffer):
    self.app = FastAPI()
    self.config = config
    self.output_frame_buffer: FrameBuffer = output_frame_buffer 

    self.logger = logging.getLogger(__name__)
    
    self._configure_routes()

  def start_server(self):
    uvicorn.run(self.app,
                host=self.config.streaming.host,
                port=self.config.streaming.port,
                log_level="info")

  def _configure_routes(self):
    @self.app.get("/")
    async def video_feed(request: Request):
      async def frame_generator():
        while True:
          if await request.is_disconnected():
            self.logger.info("Client disconnected, stopping stream")
            break
          if self.output_frame_buffer:
            frame = self.output_frame_buffer.get_latest_frame()
            if frame is not None:
              yield (b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame.tobytes() + b"\r\n") 
          await asyncio.sleep(1/60)

      return StreamingResponse(frame_generator(),
          media_type="multipart/x-mixed-replace; boundary=frame")