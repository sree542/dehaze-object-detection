#!/usr/bin/env python3
"""
End-to-End Video Dehazing Pipeline
Converts a hazy video → clear video using keyframe-guided dehazing
"""

import os
import cv2
import sys
from pathlib import Path
from dehaze_module import KeyframeGuidedDehazing


def extract_frames_from_video(video_path, output_folder, frame_interval=1):
    """Extract frames from video file"""
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")
    
    os.makedirs(output_folder, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"\n{'='*60}")
    print(f"STEP 1: EXTRACTING FRAMES FROM VIDEO")
    print(f"{'='*60}")
    print(f"Video: {video_path}")
    print(f"Total frames: {total_frames}")
    print(f"FPS: {fps}")
    print(f"Resolution: {width}x{height}\n")
    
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
            
            if saved_count % 50 == 0:
                print(f"  Extracted: {saved_count}/{total_frames // frame_interval} frames")
        
        frame_count += 1
    
    cap.release()
    print(f"\n✓ Total frames extracted: {saved_count}")
    return saved_count, fps, width, height


def load_frames_from_folder(folder_path):
    """Load frames from folder"""
    frames = []
    filenames = []
    
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    image_files = sorted([f for f in os.listdir(folder_path) 
                         if f.lower().endswith(image_extensions)])
    
    if not image_files:
        raise ValueError(f"No image files found in {folder_path}")
    
    print(f"\n{'='*60}")
    print(f"STEP 2: LOADING EXTRACTED FRAMES")
    print(f"{'='*60}")
    print(f"Found {len(image_files)} images\n")
    
    for i, filename in enumerate(image_files):
        filepath = os.path.join(folder_path, filename)
        frame = cv2.imread(filepath)
        
        if frame is None:
            print(f"Warning: Could not read {filepath}")
            continue
        
        frames.append(frame)
        filenames.append(filename)
        
        if (i + 1) % 50 == 0:
            print(f"  Loaded: {i + 1}/{len(image_files)} frames")
    
    print(f"\n✓ Total frames loaded: {len(frames)}")
    return frames, filenames


def dehaze_frames(frames, threshold=0.3):
    """Apply dehazing to frames"""
    print(f"\n{'='*60}")
    print(f"STEP 3: DEHAZING FRAMES")
    print(f"{'='*60}")
    print(f"Threshold: {threshold}\n")
    
    dehazer = KeyframeGuidedDehazing(threshold=threshold)
    dehazed_frames = dehazer.process_video(frames)
    
    print(f"\n✓ All {len(dehazed_frames)} frames dehazed")
    return dehazed_frames


def save_dehazed_frames(dehazed_frames, filenames, output_folder):
    """Save dehazed frames"""
    os.makedirs(output_folder, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"STEP 4: SAVING DEHAZED FRAMES")
    print(f"{'='*60}")
    print(f"Output folder: {output_folder}\n")
    
    for i, (frame, filename) in enumerate(zip(dehazed_frames, filenames)):
        output_path = os.path.join(output_folder, filename)
        success = cv2.imwrite(output_path, frame)
        
        if (i + 1) % 50 == 0:
            print(f"  Saved: {i + 1}/{len(dehazed_frames)} frames")
    
    print(f"\n✓ All frames saved to {output_folder}")


def create_video_from_frames(frames_folder, output_video_path, fps):
    """Create video from frames"""
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    frame_files = sorted([f for f in os.listdir(frames_folder) 
                         if f.lower().endswith(image_extensions)])
    
    if not frame_files:
        raise ValueError(f"No image files found in {frames_folder}")
    
    print(f"\n{'='*60}")
    print(f"STEP 5: CREATING OUTPUT VIDEO")
    print(f"{'='*60}")
    print(f"Input frames: {len(frame_files)}")
    print(f"FPS: {fps}\n")
    
    # Read first frame to get dimensions
    first_frame = cv2.imread(os.path.join(frames_folder, frame_files[0]))
    frame_height, frame_width = first_frame.shape[:2]
    
    print(f"Resolution: {frame_width}x{frame_height}")
    print(f"Output: {output_video_path}\n")
    
    # Initialize video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (frame_width, frame_height))
    
    for i, frame_file in enumerate(frame_files):
        frame_path = os.path.join(frames_folder, frame_file)
        frame = cv2.imread(frame_path)
        out.write(frame)
        
        if (i + 1) % 50 == 0:
            print(f"  Processed: {i + 1}/{len(frame_files)} frames")
    
    out.release()
    print(f"\n✓ Video created successfully!")


def main():
    print("\n" + "="*60)
    print("VIDEO DEHAZING PIPELINE (End-to-End)")
    print("="*60)
    
    # Configuration
    input_video = "input_video.avi"
    extracted_frames_folder = "extracted_frames"
    dehazed_frames_folder = "dehazed_output/final"
    output_video = "output_clear_video.mp4"
    threshold = 0.3
    frame_interval = 1  # 1 = process all frames
    
    try:
        # Step 1: Extract frames
        num_frames, fps, width, height = extract_frames_from_video(
            input_video, extracted_frames_folder, frame_interval)
        
        # Step 2: Load frames
        frames, filenames = load_frames_from_folder(extracted_frames_folder)
        
        # Step 3: Dehaze
        dehazed_frames = dehaze_frames(frames, threshold)
        
        # Step 4: Save dehazed frames
        save_dehazed_frames(dehazed_frames, filenames, dehazed_frames_folder)
        
        # Step 5: Create output video
        create_video_from_frames(dehazed_frames_folder, output_video, fps)
        
        print(f"\n{'='*60}")
        print(f"✓ DEHAZING COMPLETE!")
        print(f"{'='*60}")
        print(f"Input video: {input_video}")
        print(f"Output video: {output_video}")
        print(f"Total frames processed: {len(dehazed_frames)}")
        print(f"{'='*60}\n")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
