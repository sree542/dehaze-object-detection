import cv2
import numpy as np

def select_keyframe(video_tensor):
    """
    video_tensor: torch.Tensor (T, 3, H, W)
    returns: index of key frame
    """
    video_np = video_tensor.permute(0, 2, 3, 1).cpu().numpy()
    hist_diffs = []

    prev_hist = None

    for i in range(len(video_np)):
        gray = cv2.cvtColor(
            (video_np[i] * 255).astype(np.uint8),
            cv2.COLOR_RGB2GRAY
        )

        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        hist = cv2.normalize(hist, hist).flatten()

        if prev_hist is None:
            hist_diffs.append(0)
        else:
            diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CHISQR)
            hist_diffs.append(diff)

        prev_hist = hist

    return int(np.argmax(hist_diffs))
