import cv2
import torch
import numpy as np

from archs.simple_dehaze_net import Encoder, Decoder
from archs.flow_guided_cosine_attention import FlowGuidedCosineAttention
from models.dehaze_video_model import DehazeVideoModel

# ---------------- DEVICE ----------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

# ---------------- LOAD DEHAZE MODEL ----------------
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
print("✅ Dehazing model loaded")

# ---------------- OPEN VIDEO ----------------
video_path = r"C:\Users\CIDRIE03\Desktop\mainproj\input_video.avi"
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("❌ Cannot open video")
    exit()

# ---------------- READ ONLY FIRST FRAME ----------------
ret, frame = cap.read()
if not ret:
    print("❌ Cannot read frame")
    exit()

print("✅ First frame captured")

# ---------------- BGR → RGB ----------------
rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

# ---------------- TO TENSOR ----------------
tensor = torch.from_numpy(rgb).float() / 255.0
tensor = tensor.permute(2, 0, 1).unsqueeze(0).to(device)

# ---------------- DEHAZE ----------------
with torch.no_grad():
    dehazed = dehaze_model(tensor)[0].clamp(0, 1)

# ---------------- TENSOR → IMAGE ----------------
dehazed_img = (dehazed.permute(1, 2, 0).cpu().numpy() * 255).astype("uint8")
dehazed_img = np.ascontiguousarray(dehazed_img)

# ---------------- RGB → BGR ----------------
dehazed_bgr = cv2.cvtColor(dehazed_img, cv2.COLOR_RGB2BGR)

# ---------------- SHOW ----------------
cv2.imshow("Original Frame", frame)
cv2.imshow("Dehazed Frame", dehazed_bgr)

print("Press any key to exit...")
cv2.waitKey(0)

# ---------------- CLEANUP ----------------
cap.release()
cv2.destroyAllWindows()

print("✅ Done")
