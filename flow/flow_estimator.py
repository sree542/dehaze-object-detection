import cv2
import numpy as np
import torch

def compute_flow(key_frame, frame):
    """
    key_frame: torch.Tensor (3, H, W)
    frame:     torch.Tensor (3, H, W)
    return:    flow tensor (2, H, W)
    """

    # convert to numpy grayscale
    kf = key_frame.permute(1, 2, 0).cpu().numpy()
    fr = frame.permute(1, 2, 0).cpu().numpy()

    kf_gray = cv2.cvtColor((kf * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    fr_gray = cv2.cvtColor((fr * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)

    flow = cv2.calcOpticalFlowFarneback(
        kf_gray, fr_gray,
        None,
        pyr_scale=0.5,
        levels=3,
        winsize=15,
        iterations=3,
        poly_n=5,
        poly_sigma=1.2,
        flags=0
    )

    # (H, W, 2) → (2, H, W)
    flow = torch.from_numpy(flow).permute(2, 0, 1).float()

    return flow
