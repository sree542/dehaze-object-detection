import cv2
import os
from pathlib import Path


def create_video_from_frames(frames_folder, output_video_path, fps=30, frame_width=640, frame_height=480):
    """
    Create a video from a sequence of frames.
    
    Args:
        frames_folder: Folder containing frame images
        output_video_path: Path to save output video
        fps: Frames per second for output video
        frame_width: Width of frames
        frame_height: Height of frames
    """
    # Get sorted list of frame files
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    frame_files = sorted([f for f in os.listdir(frames_folder) 
                         if f.lower().endswith(image_extensions)])
    
    if not frame_files:
        raise ValueError(f"No image files found in {frames_folder}")
    
    print(f"Creating video from {len(frame_files)} frames...")
    print(f"  FPS: {fps}")
    print(f"  Resolution: {frame_width}x{frame_height}")
    print(f"  Output: {output_video_path}\n")
    
    # Initialize video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (frame_width, frame_height))
    
    for i, frame_file in enumerate(frame_files):
        frame_path = os.path.join(frames_folder, frame_file)
        frame = cv2.imread(frame_path)
        
        if frame is None:
            print(f"  Warning: Could not read {frame_file}")
            continue
        
        # Resize if necessary
        if frame.shape[0] != frame_height or frame.shape[1] != frame_width:
            frame = cv2.resize(frame, (frame_width, frame_height))
        
        out.write(frame)
        
        if (i + 1) % 50 == 0:
            print(f"  Processed: {i + 1}/{len(frame_files)} frames")
    
    out.release()
    print(f"\nVideo created successfully: {output_video_path}")


if __name__ == "__main__":
    # Configuration
    frames_folder = "dehazed_output/video_01"
    output_video_path = "output_clear_video.mp4"
    fps = 30
    
    create_video_from_frames(frames_folder, output_video_path, fps)
