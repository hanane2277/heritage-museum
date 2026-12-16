import torch
import os
from PIL import Image
from torchvision import transforms

# Use the GPU if PyTorch can see it, otherwise fall back to the CPU
def get_device():
    if torch.cuda.is_available():
        return torch.device('cuda')
    return torch.device('cpu')


def load_image(path, max_size=512):
    # Always convert to RGB: some images are grayscale or have a 4th (alpha) channel
    image = Image.open(path).convert('RGB')
    # Shrink big images so the longer side is max_size (saves GPU memory)
    width, height = image.size
    scale = max_size / max(width, height)
    if scale < 1:
        new_width = int(width * scale)
        new_height = int(height * scale)
        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    return image

# Turn a PIL image into a tensor of shape [1, 3, H, W] with values between 0 and 1
def image_to_tensor(image, device):
    image = image.convert('RGB')
    to_tensor = transforms.ToTensor()
    tensor = to_tensor(image)
    tensor = tensor.unsqueeze(0)
    return tensor.to(device)


# Turn a tensor of shape [1, 3, H, W] back into a PIL image
def tensor_to_image(tensor):
    tensor = tensor.detach().cpu().squeeze(0)
    tensor = tensor.clamp(0, 1)
    to_pil = transforms.ToPILImage()
    return to_pil(tensor)

# Save a PIL image to disk and create the folder if it does not exist yet
def save_image(image, path):
    folder = os.path.dirname(path)
    if folder != '':
        os.makedirs(folder, exist_ok=True)
    image.save(path)