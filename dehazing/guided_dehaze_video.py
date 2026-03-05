import torch

from keyframe.histogram_keyframe import select_keyframe
from flow.flow_estimator import compute_flow

def dehaze_video_clip(video, model, attention):
    """
    video: (T,3,H,W)
    returns: dehazed_video (T,3,H,W)
    """

    T = video.shape[0]

    # 1. key frame
    key_idx = select_keyframe(video)
    key_frame = video[key_idx]

    # 2. dehaze key frame (GRADIENTS ENABLED)
    D_key = model.dehaze_single(key_frame)

    # extract key features ONCE
    key_feat = model.encoder(D_key.unsqueeze(0))

    outputs = []

    for i in range(T):
        frame = video[i]
        flow = compute_flow(key_frame, frame).unsqueeze(0).to(video.device)

        frame_feat = model.encoder(frame.unsqueeze(0))
        fused_feat = attention(frame_feat, key_feat, flow)
        out = model.decoder(fused_feat)

        outputs.append(out.squeeze(0))

    return torch.stack(outputs)
