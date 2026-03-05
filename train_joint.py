import torch
from torch.utils.data import DataLoader
from ultralytics import YOLO

# ---------------- imports ----------------
from archs.simple_dehaze_net import Encoder, Decoder
from archs.flow_guided_cosine_attention import FlowGuidedCosineAttention
from models.dehaze_video_model import DehazeVideoModel
from data.video_folder_dataset import VideoFolderDataset

# ---- dehazing losses ----
from losses.l1_loss import L1Loss
from losses.ssim_loss import SSIMLoss
from losses.perceptual_loss import PerceptualLoss
from losses.temporal_loss import TemporalLoss
from losses.combined_loss import CombinedDehazeLoss

# ---------------- setup ----------------
device = "cuda" if torch.cuda.is_available() else "cpu"
epochs = 40
lr = 1e-4

print("Using device:", device)

# ---------------- dataset ----------------
train_ds = VideoFolderDataset("dataset", split="train")
train_loader = DataLoader(
    train_ds,
    batch_size=1,
    shuffle=True,
    num_workers=0   # Windows-safe
)

# ---------------- models ----------------
encoder = Encoder().to(device)
decoder = Decoder().to(device)
attention = FlowGuidedCosineAttention(channels=64).to(device)

dehaze_model = DehazeVideoModel(
    encoder,
    decoder,
    attention
).to(device)

# ---- YOLO (FORWARD ONLY, TRAINABLE) ----
yolo = YOLO("yolov8n.pt")   # use pretrained weights
yolo_model = yolo.model.to(device)
yolo_model.train()          # allow gradients

# ---------------- losses ----------------
l1_loss = L1Loss().to(device)
ssim_loss = SSIMLoss().to(device)
perc_loss = PerceptualLoss().to(device)
temp_loss = TemporalLoss().to(device)

dehaze_loss_fn = CombinedDehazeLoss(
    l1=l1_loss,
    ssim=ssim_loss,
    perceptual=perc_loss,
    temporal=temp_loss,
    w_l1=1.0,
    w_ssim=1.0,
    w_perc=0.1,
    w_temp=0.5
)

# ---------------- optimizer ----------------
optimizer = torch.optim.Adam(
    list(dehaze_model.parameters()) +
    list(yolo_model.parameters()),
    lr=lr
)

# ---------------- training loop ----------------
for epoch in range(epochs):
    dehaze_model.train()
    yolo_model.train()

    total_loss = 0.0
    total_dehaze = 0.0
    total_detect = 0.0

    for batch in train_loader:
        video = batch["video"].to(device).squeeze(0)  # (T,3,H,W)

        # ---------- forward (dehazing) ----------
        dehazed_video = dehaze_model(video)

        # ---------- dehazing loss ----------
        loss_dehaze = dehaze_loss_fn(dehazed_video, video)

        # ---------- proxy detection loss ----------
        loss_detect = 0.0

        for t in range(dehazed_video.shape[0]):
            frame = dehazed_video[t].unsqueeze(0)

            # YOLO forward (returns predictions)
            preds = yolo_model(frame)

            # proxy loss: encourage confident detections
            # preds[0] shape: (num_boxes, 6) → x,y,w,h,conf,cls
            if preds[0].numel() > 0:
                conf = preds[0][:, 4]          # objectness scores
                target_conf = 0.7
                loss_detect += (conf.mean() - target_conf).abs()


        loss_detect = loss_detect / dehazed_video.shape[0]

        # ---------- joint loss ----------
        loss = loss_dehaze + 0.05 * loss_detect

        # ---------- backward ----------
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        total_dehaze += loss_dehaze.item()
        total_detect += loss_detect.item()

    print(
        f"Epoch {epoch+1}/{epochs} | "
        f"Dehaze: {total_dehaze/len(train_loader):.4f} | "
        f"Detect(proxy): {total_detect/len(train_loader):.4f} | "
        f"Total: {total_loss/len(train_loader):.4f}"
    )

# ===============================
# save trained models (AFTER training)
# ===============================
import os
os.makedirs("checkpoints", exist_ok=True)

torch.save(dehaze_model.state_dict(), "checkpoints/dehaze_model.pth")
torch.save(yolo_model.state_dict(), "checkpoints/yolo_model.pth")

print("✅ Models saved to checkpoints/")
