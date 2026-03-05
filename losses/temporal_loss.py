import torch
import torch.nn as nn
from flow.flow_estimator import compute_flow

class TemporalLoss(nn.Module):
    def __init__(self):
        super().__init__()
        self.l1 = nn.L1Loss()

    def forward(self, dehazed_video, original_video):
        """
        dehazed_video: (T,3,H,W)
        original_video: (T,3,H,W)
        """
        loss = 0.0
        T = dehazed_video.shape[0]

        for i in range(1, T):
            flow = compute_flow(original_video[i-1], original_video[i]).to(dehazed_video.device)
            warped = self.warp(dehazed_video[i-1], flow)
            loss += self.l1(warped, dehazed_video[i])

        return loss / (T - 1)

    def warp(self, img, flow):
        B, C, H, W = 1, *img.shape
        img = img.unsqueeze(0)
        flow = flow.unsqueeze(0)

        grid_y, grid_x = torch.meshgrid(
            torch.arange(H), torch.arange(W), indexing='ij'
        )
        grid = torch.stack((grid_x, grid_y), 2).float().to(img.device)
        grid = grid.unsqueeze(0)

        flow = flow.permute(0, 2, 3, 1)
        grid = grid + flow

        grid[..., 0] = 2.0 * grid[..., 0] / (W - 1) - 1.0
        grid[..., 1] = 2.0 * grid[..., 1] / (H - 1) - 1.0

        return nn.functional.grid_sample(img, grid, align_corners=True).squeeze(0)
