import torch

def dehaze_keyframe(model, key_frame):
    """
    model: DVD dehazing model
    key_frame: torch.Tensor (3, H, W)
    return: dehazed key frame (3, H, W)
    """

    model.eval()

    with torch.no_grad():
        inp = key_frame.unsqueeze(0)   # (1, 3, H, W)
        out = model(inp)
        dehazed = out.squeeze(0)

    return dehazed
