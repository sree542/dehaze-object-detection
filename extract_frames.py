import cv2
import os
from pathlib import Path


def extract_frames_from_video(video_path, output_folder, frame_interval=1):
    """
    Extract frames from a video file.
    
    Args:
        video_path: Path to video file
        output_folder: Folder to save extracted frames
        frame_interval: Extract every Nth frame (1 = all frames)
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")
    
    os.makedirs(output_folder, exist_ok=True)
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"Video Info:")
    print(f"  Total frames: {total_frames}")
    print(f"  FPS: {fps}")
    print(f"  Extracting every {frame_interval} frame(s)\n")
    
    frame_count = 0
    saved_count = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            break
        
        if frame_count % frame_interval == 0:
            filename = f"frame_{saved_count:06d}.jpg"
            filepath = os.path.join(output_folder, filename)
            cv2.imwrite(filepath, frame)
            saved_count += 1
            
            if saved_count % 10 == 0:
                print(f"  Extracted: {saved_count} frames")
        
        frame_count += 1
    
    cap.release()
    print(f"\nTotal frames extracted: {saved_count}")
    return saved_count, fps


if __name__ == "__main__":
    # Configuration
    video_path = "input_hazy_video.mp4"
    output_folder = "extracted_frames"
    frame_interval = 1  # Extract all frames
    
    extract_frames_from_video(video_path, output_folder, frame_interval)
