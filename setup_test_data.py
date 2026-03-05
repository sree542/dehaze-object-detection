import cv2
import numpy as np
import os

def create_test_images(output_folder, num_images=5):
    """
    Create synthetic test images for dehazing.
    """
    os.makedirs(output_folder, exist_ok=True)
    
    print(f"Creating {num_images} test images in {output_folder}...")
    
    for i in range(num_images):
        # Create a synthetic image with some content
        height, width = 480, 640
        img = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Add some colored rectangles to simulate content
        cv2.rectangle(img, (50, 50), (200, 200), (0, 255, 0), -1)
        cv2.rectangle(img, (300, 100), (500, 300), (255, 0, 0), -1)
        cv2.circle(img, (320, 400), 80, (0, 0, 255), -1)
        
        # Add some haze effect (reduce contrast, add white overlay)
        haze = np.ones_like(img, dtype=np.float32) * 150
        img_float = img.astype(np.float32)
        img_hazed = cv2.addWeighted(img_float, 0.5, haze, 0.5, 0)
        img_hazed = np.clip(img_hazed, 0, 255).astype(np.uint8)
        
        # Save image
        filename = f"frame_{i:04d}.jpg"
        filepath = os.path.join(output_folder, filename)
        cv2.imwrite(filepath, img_hazed)
        print(f"  Created: {filename}")
    
    print(f"Test images created successfully!\n")

if __name__ == "__main__":
    test_folder = "dataset/images/train/video_01"
    create_test_images(test_folder, num_images=5)
