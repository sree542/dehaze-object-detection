# dehaze_module.py

from keyframe_selector import select_keyframes
from dcp import run_dcp
from parameter_propagation import apply_dcp_parameters


class KeyframeGuidedDehazing:
    def __init__(self, threshold=0.3):
        self.threshold = threshold
        self.current_A = None
        self.current_t = None

    def process_video(self, video_frames):
        """
        video_frames: list of BGR frames (numpy arrays)

        return: list of dehazed frames
        """

        keyframes = select_keyframes(video_frames, self.threshold)
        dehazed_frames = []

        for i, frame in enumerate(video_frames):

            if i in keyframes:
                # Run full DCP
                J, A, t = run_dcp(frame)
                self.current_A = A
                self.current_t = t
                dehazed_frames.append(J)

            else:
                # Use keyframe parameters
                J = apply_dcp_parameters(frame, self.current_A, self.current_t)
                dehazed_frames.append(J)

        return dehazed_frames