# parameter_propagation.py

import numpy as np


def apply_dcp_parameters(frame, A, transmission, t0=0.1):
    """
    frame: BGR uint8
    A: atmospheric light (3,)
    transmission: transmission map from keyframe
    """

    img = frame.astype(np.float32) / 255.0

    transmission = np.maximum(transmission, t0)

    J = (img - A) / transmission[:, :, None] + A
    J = np.clip(J, 0, 1)

    return (J * 255).astype(np.uint8)