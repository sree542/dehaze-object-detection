import torch.nn as nn
from dehazing.guided_dehaze_video import dehaze_video_clip

class DehazeVideoModel(nn.Module):
    def __init__(self, encoder, decoder, attention):
        super().__init__()
        self.encoder = encoder
        self.decoder = decoder
        self.attention = attention

    def dehaze_single(self, frame):
        feat = self.encoder(frame.unsqueeze(0))
        out = self.decoder(feat)
        return out.squeeze(0)

    def forward(self, video):
        return dehaze_video_clip(video, self, self.attention)
