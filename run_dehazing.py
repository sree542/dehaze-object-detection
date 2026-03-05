import cv2
import os
from pathlib import Path
from dehaze_module import KeyframeGuidedDehazing


def load_frames_from_folder(folder_path):
    """
    Load all image frames from a folder in sorted order.
    
    Args:
        folder_path: Path to the folder containing images
        
    Returns:
        List of BGR numpy arrays and list of filenames
    """
    frames = []
    filenames = []
    
    # Get all image files
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    image_files = sorted([f for f in os.listdir(folder_path) 
                         if f.lower().endswith(image_extensions)])
    
    if not image_files:
        raise ValueError(f"No image files found in {folder_path}")
    
    print(f"Found {len(image_files)} images in {folder_path}")
    
    for filename in image_files:
        filepath = os.path.join(folder_path, filename)
        frame = cv2.imread(filepath)
        
        if frame is None:
            print(f"Warning: Could not read {filepath}")
            continue
        
        frames.append(frame)
        filenames.append(filename)
        print(f"  Loaded: {filename}")
    
    return frames, filenames


def save_dehazed_frames(dehazed_frames, filenames, output_folder):
    """
    Save dehazed frames to output folder, preserving original filenames.
    
    Args:
        dehazed_frames: List of dehazed BGR frames
        filenames: List of original filenames
        output_folder: Path to output folder
    """
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    print(f"\nSaving dehazed frames to {output_folder}")
    
    for frame, filename in zip(dehazed_frames, filenames):
        output_path = os.path.join(output_folder, filename)
        success = cv2.imwrite(output_path, frame)
        
        if success:
            print(f"  Saved: {filename}")
        else:
            print(f"  Error: Failed to save {filename}")


def run_dehazing(input_folder, output_folder, threshold=0.3):
    """
    Process video frames with keyframe-guided dehazing.
    
    Args:
        input_folder: Path to folder containing input images
        output_folder: Path to folder for saving dehazed images
        threshold: Keyframe selection threshold (default: 0.3)
    """
    print(f"Starting dehazing process...")
    print(f"Input folder: {input_folder}")
    print(f"Output folder: {output_folder}")
    print(f"Threshold: {threshold}\n")
    
    # Load frames
    print("Loading frames...")
    frames, filenames = load_frames_from_folder(input_folder)
    print(f"Successfully loaded {len(frames)} frames\n")
    
    # Initialize dehazing module
    print("Initializing KeyframeGuidedDehazing...")
    dehazer = KeyframeGuidedDehazing(threshold=threshold)
    
    # Process video frames
    print("Processing frames with keyframe-guided dehazing...")
    dehazed_frames = dehazer.process_video(frames)
    print(f"Processing complete. Dehazed {len(dehazed_frames)} frames\n")
    
    # Save dehazed frames
    save_dehazed_frames(dehazed_frames, filenames, output_folder)
    
    print("\nDehazing completed successfully!")


if __name__ == "__main__":
    # Configuration
    input_folder = "dataset/images/train/video_01"
    output_folder = "dehazed_output/video_01"
    threshold = 0.3
    
    # Run dehazing
    run_dehazing(input_folder, output_folder, threshold)
