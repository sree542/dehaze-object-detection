# keyframe_selector.py

import cv2
import numpy as np


def compute_histogram(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
    cv2.normalize(hist, hist)
    return hist


def select_keyframes(video_frames, threshold=0.3):
    """
    video_frames: list of BGR frames (numpy arrays)
    threshold: histogram difference threshold

    return: list of keyframe indices
    """
    keyframes = [0]  # first frame is always keyframe

    prev_hist = compute_histogram(video_frames[0])

    for i in range(1, len(video_frames)):
        curr_hist = compute_histogram(video_frames[i])
        diff = cv2.compareHist(prev_hist, curr_hist, cv2.HISTCMP_BHATTACHARYYA)

        if diff > threshold:
            keyframes.append(i)
            prev_hist = curr_hist

    return keyframes