import torch
from model import MobileTinyUNet

MODEL_PATH = "VegModel.pth"

device = "cuda" if torch.cuda.is_available() else "cpu"

print("Device:", device)
print("Loading model...")

model = MobileTinyUNet(num_labels=6, alpha=0.75)

checkpoint = torch.load(
    MODEL_PATH,
    map_location=device,
    weights_only=False
)

model.load_state_dict(checkpoint)
model.to(device)
model.eval()

print("================================")
print("MODEL LOADED SUCCESSFULLY")
print("================================")

dummy_input = torch.randn(1, 3, 128, 128).to(device)

with torch.no_grad():
    segmentation_output, classification_output = model(dummy_input)

print("Input shape:", dummy_input.shape)
print("Segmentation output:", segmentation_output.shape)
print("Classification output:", classification_output.shape)