import os

class VideoStream:
    def __init__(self, filename):
        self.filename = filename
        self.frameNum = 0
        self.frames = []  
        
        try:
            self.file = open(filename, 'rb')
            self.preprocess_video()
        except:
            raise IOError(f"Could not open video file: {filename}")

    def preprocess_video(self):
        
        # Read 5 bytes
        self.file.seek(0)
        head = self.file.read(5)
        self.file.seek(0)
        
        is_legacy_format = False
        try:
            val = int(head)
            is_legacy_format = True
            print("[VideoStream] Mode: Legacy Lab Format (5-byte header).")
        except ValueError:
            print("[VideoStream] Mode: Standard MJPEG/HD Format (Smart Scan).")
            pass

        if is_legacy_format:
            data = self.file.read()
            offset = 0
            size = len(data)
            while offset < size:
                try:
                    framelength_str = data[offset : offset+5]
                    if not framelength_str: break
                    framelength = int(framelength_str)
                    
                    self.frames.append((offset + 5, framelength))
                    
                    offset += 5 + framelength
                except:
                    break
        else:
            data = self.file.read()
            start = 0
            while True:
                start = data.find(b'\xff\xd8', start)
                if start == -1: break
                
                end = data.find(b'\xff\xd9', start)
                if end == -1: break
                
                end += 2
                
                self.frames.append((start, end - start))
                start = end 

        print(f"[VideoStream] Indexed {len(self.frames)} frames successfully.")
        
        self.frameNum = 0

    def nextFrame(self):
        """Get next frame."""
        if self.frameNum < len(self.frames):
            offset, length = self.frames[self.frameNum]
            
            self.file.seek(offset)

            # Read the current frame
            data = self.file.read(length)
            
            self.frameNum += 1
            return data
        return None
        
    def frameNbr(self):
        """Get frame number."""
        return self.frameNum