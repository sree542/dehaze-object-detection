import cv2
import torch
import numpy as np
from ultralytics import YOLO

from archs.simple_dehaze_net import Encoder, Decoder
from archs.flow_guided_cosine_attention import FlowGuidedCosineAttention
from models.dehaze_video_model import DehazeVideoModel

# ---------------- setup ----------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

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
yolo = YOLO("yolov8n.pt")

# ---------------- input video (AVI ONLY) ----------------
video_path = r"C:\Users\CIDRIE03\Desktop\mainproj\input_video.avi"
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("❌ ERROR: Cannot open input video")
    exit()

fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

print(f"Video info: {width}x{height} @ {fps:.2f} FPS")

# ---------------- output videos (AVI + XVID) ----------------
fourcc = cv2.VideoWriter_fourcc(*"XVID")

dehazed_out = cv2.VideoWriter(
    "output_dehazed.avi", fourcc, fps, (width, height)
)

detected_out = cv2.VideoWriter(
    "output_detected.avi", fourcc, fps, (width, height)
)

# ---------------- display windows ----------------
cv2.namedWindow("Dehazed", cv2.WINDOW_NORMAL)
cv2.namedWindow("Detected", cv2.WINDOW_NORMAL)

frame_count = 0

# ---------------- process video ----------------
with torch.no_grad():
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1



        # ---- OpenCV BGR -> RGB ----
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # ---- to tensor (T=1,3,H,W) ----
        tensor = torch.from_numpy(rgb).float() / 255.0
        tensor = tensor.permute(2, 0, 1).unsqueeze(0).to(device)

        # ---- dehazing ----
        dehazed = dehaze_model(tensor)[0].clamp(0, 1)

        # ---- tensor -> image ----
        dehazed_img = (dehazed.permute(1, 2, 0).cpu().numpy() * 255).astype("uint8")
        dehazed_img = np.ascontiguousarray(dehazed_img)


        # ---- YOLO detection ----
        results = yolo(dehazed_img, conf=0.25)
        detected_img = results[0].plot(img=dehazed_img)

        # ---- RGB -> BGR ----
        dehazed_bgr = cv2.cvtColor(dehazed_img, cv2.COLOR_RGB2BGR)
        detected_bgr = cv2.cvtColor(detected_img, cv2.COLOR_RGB2BGR)

        # ---- write videos ----
        dehazed_out.write(dehazed_bgr)
        detected_out.write(detected_bgr)

        # ---- show live ----
        cv2.imshow("Dehazed", dehazed_bgr)
        cv2.imshow("Detected", detected_bgr)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

# ---------------- cleanup ----------------
cap.release()
dehazed_out.release()
detected_out.release()
cv2.destroyAllWindows()

print(f"✅ Video processing completed. Frames processed: {frame_count}")
