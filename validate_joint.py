import torch
from torch.utils.data import DataLoader
from ultralytics import YOLO

from archs.simple_dehaze_net import Encoder, Decoder
from archs.flow_guided_cosine_attention import FlowGuidedCosineAttention
from models.dehaze_video_model import DehazeVideoModel
from data.video_folder_dataset import VideoFolderDataset

from losses.l1_loss import L1Loss
from losses.ssim_loss import SSIMLoss

# ---------------- setup ----------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

# ---------------- dataset ----------------
val_ds = VideoFolderDataset("dataset", split="val")
val_loader = DataLoader(val_ds, batch_size=1, shuffle=False)

# ---------------- models ----------------
encoder = Encoder().to(device)
decoder = Decoder().to(device)
attention = FlowGuidedCosineAttention(channels=64).to(device)

dehaze_model = DehazeVideoModel(
    encoder,
    decoder,
    attention
).to(device)

dehaze_model.load_state_dict(
    torch.load("checkpoints/dehaze_model.pth", map_location=device)
)

# ---- YOLO (inference only) ----
yolo = YOLO("yolov8n.pt").to(device)

dehaze_model.eval()

# ---------------- losses ----------------
l1 = L1Loss().to(device)
ssim = SSIMLoss().to(device)

total_l1 = 0.0
total_ssim = 0.0
count = 0

# ---------------- validation loop ----------------
with torch.no_grad():
    for batch in val_loader:
        video = batch["video"].to(device).squeeze(0)   # (T,3,H,W)

        # ---- dehazing ----
        dehazed_video = dehaze_model(video)

        # ---- dehazing metrics ----
        total_l1 += l1(dehazed_video, video).item()
        total_ssim += (1.0 - ssim(dehazed_video, video).item())

        # ---- YOLO inference (NO LOSS) ----
        for t in range(dehazed_video.shape[0]):
            frame = dehazed_video[t].unsqueeze(0)
            _ = yolo(frame)   # inference only

        count += 1

# ---------------- results ----------------
print("\nValidation Results")
print("------------------")
print(f"Avg L1 Loss   : {total_l1 / count:.4f}")
print(f"Avg SSIM Loss : {total_ssim / count:.4f}")
