import torch
import open_clip
import numpy as np

_MODEL = open_clip.create_model_and_transforms(
            model_name="ViT-B-32",
            pretrained="openai"
        )[0]
_TOKENIZER = open_clip.get_tokenizer("ViT-B-32")
_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
_MODEL = _MODEL.to(_DEVICE)
_MODEL.eval()

@torch.no_grad()
def text_to_clip_embedding(text: str) -> np.ndarray:
    if not text or not isinstance(text, str):
        raise ValueError("Input text must be a non-empty string")
    tokens = _TOKENIZER([text]).to(_DEVICE)
    vec = _MODEL.encode_text(tokens)
    vec = vec / vec.norm(dim=-1, keepdim=True)
    return vec.cpu().numpy()[0]
