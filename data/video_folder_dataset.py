import os
import cv2
import torch
from torch.utils.data import Dataset

class VideoFolderDataset(Dataset):
    def __init__(self, root_dir, split="train", resize=(256, 256)):
        """
        root_dir: path to dataset/
        split: 'train' or 'val'
        """
        self.image_root = os.path.join(root_dir, "images", split)
        self.label_root = os.path.join(root_dir, "labels", split)
        self.resize = resize

        # list all clip folders (name-agnostic)
        self.clips = [
            d for d in sorted(os.listdir(self.image_root))
            if os.path.isdir(os.path.join(self.image_root, d))
        ]

    def __len__(self):
        return len(self.clips)

    def __getitem__(self, idx):
        clip_name = self.clips[idx]

        img_clip_path = os.path.join(self.image_root, clip_name)
        lbl_clip_path = os.path.join(self.label_root, clip_name)

        frame_files = sorted([
            f for f in os.listdir(img_clip_path)
            if f.lower().endswith((".jpg", ".png", ".jpeg"))
        ])

        frames = []
        labels = []

        for f in frame_files:
            # ---- IMAGE ----
            img_path = os.path.join(img_clip_path, f)
            img = cv2.imread(img_path)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, self.resize)
            img = img / 255.0
            img = torch.from_numpy(img).permute(2, 0, 1).float()
            frames.append(img)

            # ---- LABEL ----
            label_file = f.rsplit(".", 1)[0] + ".txt"
            label_path = os.path.join(lbl_clip_path, label_file)

            if os.path.exists(label_path):
                with open(label_path, "r") as lf:
                    label_lines = lf.readlines()
                labels.append(label_lines)
            else:
                labels.append([])  # frame without objects

        frames = torch.stack(frames)  # (T, C, H, W)

        return {
            "video": frames,          # video clip
            "labels": labels,         # list of YOLO labels per frame
            "clip_name": clip_name
        }
