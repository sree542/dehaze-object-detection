import os
import cv2
import torch
import numpy as np
from ultralytics import YOLO

from archs.simple_dehaze_net import Encoder, Decoder
from archs.flow_guided_cosine_attention import FlowGuidedCosineAttention
from models.dehaze_video_model import DehazeVideoModel
from data.video_folder_dataset import VideoFolderDataset

# ---------------- setup ----------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

# ---------------- load test dataset ----------------
test_ds = VideoFolderDataset("dataset", split="val")  # using val as test

# ---------------- load dehazing model ----------------
encoder = Encoder().to(device)
decoder = Decoder().to(device)
attention = FlowGuidedCosineAttention(channels=64).to(device)

dehaze_model = DehazeVideoModel(
    encoder, decoder, attention
).to(device)

dehaze_model.load_state_dict(
    torch.load("checkpoints/dehaze_model.pth", map_location=device)
)
dehaze_model.eval()

# ---------------- load YOLO ----------------
yolo = YOLO("yolov8n.pt")   # replace with your trained weights if any
yolo_model = yolo.model.to(device)
yolo_model.eval()

# ---------------- output folders ----------------
os.makedirs("outputs/dehazed", exist_ok=True)
os.makedirs("outputs/detected", exist_ok=True)

# ---------------- testing loop ----------------
with torch.no_grad():
    for idx in range(len(test_ds)):
        sample = test_ds[idx]
        video = sample["video"].to(device)   # (T, 3, H, W)
        clip_name = f"clip_{idx:03d}"

        # ---------- dehazing ----------
        dehazed = dehaze_model(video)  # (T, 3, H, W)

        for t in range(dehazed.shape[0]):
            # tensor -> numpy image
            frame = dehazed[t].cpu().permute(1, 2, 0).numpy()
            frame = (frame * 255).astype("uint8")

            # 🔥 IMPORTANT: make frame contiguous
            frame = np.ascontiguousarray(frame)

            # ---------- save dehazed frame ----------
            os.makedirs(f"outputs/dehazed/{clip_name}", exist_ok=True)
            cv2.imwrite(
                f"outputs/dehazed/{clip_name}/frame_{t:03d}.jpg",
                frame
            )

            # ---------- YOLO detection ----------
            results = yolo(frame, conf=0.25)

            # explicitly pass frame to avoid assertion error
            annotated = results[0].plot(img=frame)

            # ---------- save detected frame ----------
            os.makedirs(f"outputs/detected/{clip_name}", exist_ok=True)
            cv2.imwrite(
                f"outputs/detected/{clip_name}/frame_{t:03d}.jpg",
                annotated
            )

print("✅ Testing completed successfully.")
