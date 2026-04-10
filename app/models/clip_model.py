import torch
import open_clip
import numpy as np
from PIL import Image

_model = None
_preprocess = None
_device = None

def get_model():
    global _model, _preprocess, _device
    if _model is None:
        _device = "cuda" if torch.cuda.is_available() else "cpu"
        _model, _, _preprocess = open_clip.create_model_and_transforms(
            "ViT-B-32", pretrained="laion2b_s34b_b79k"
        )
        _model.eval().to(_device)
    return _model, _preprocess, _device

@torch.no_grad()
def embed_frames(frame_paths: list[str], batch_size: int = 32) -> np.ndarray:
    model, preprocess, device = get_model()
    all_emb = []
    for i in range(0, len(frame_paths), batch_size):
        batch = [preprocess(Image.open(p)) for p in frame_paths[i:i+batch_size]]
        t = torch.stack(batch).to(device)
        emb = model.encode_image(t)
        emb = emb / emb.norm(dim=-1, keepdim=True)
        all_emb.append(emb.cpu().numpy())
    return np.vstack(all_emb)