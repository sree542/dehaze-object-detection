import torch
import torch.nn as nn
import torch.nn.functional as F

class FlowGuidedCosineAttention(nn.Module):
    def __init__(self, channels):
        super().__init__()
        self.eps = 1e-6
        self.conv_fuse = nn.Conv2d(channels * 2, channels, 3, padding=1)

    def warp(self, feat, flow):
        """
        feat: (B, C, H, W)
        flow: (B, 2, H, W)
        """
        B, C, H, W = feat.size()

        grid_y, grid_x = torch.meshgrid(
            torch.arange(H), torch.arange(W), indexing='ij'
        )
        grid = torch.stack((grid_x, grid_y), 2).float().to(feat.device)
        grid = grid.unsqueeze(0).repeat(B, 1, 1, 1)

        flow = flow.permute(0, 2, 3, 1)
        grid = grid + flow

        grid[..., 0] = 2.0 * grid[..., 0] / (W - 1) - 1.0
        grid[..., 1] = 2.0 * grid[..., 1] / (H - 1) - 1.0

        return F.grid_sample(feat, grid, align_corners=True)

    def forward(self, feat_i, feat_k, flow):
        """
        feat_i: (B, C, H, W)  → current frame features
        feat_k: (B, C, H, W)  → key-frame features
        flow:   (B, 2, H, W)
        """

        feat_k_warp = self.warp(feat_k, flow)

        # cosine similarity
        sim = F.cosine_similarity(
            feat_i, feat_k_warp, dim=1, eps=self.eps
        ).unsqueeze(1)  # (B,1,H,W)

        # attention-weighted key features
        attn_feat = feat_k_warp * sim

        # fuse
        fused = torch.cat([feat_i, attn_feat], dim=1)
        out = self.conv_fuse(fused)

        return out
