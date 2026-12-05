import torch

from model import MobileTinyUNet


MODEL_PATH = "VegModel.pth"


# Device
device = (
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


print("Device:", device)


# Create model
model = MobileTinyUNet(
    num_labels=6,
    alpha=0.75
)


# Load trained weights
checkpoint = torch.load(
    MODEL_PATH,
    map_location=device
)


model.load_state_dict(
    checkpoint
)


model.to(device)

model.eval()


print("================================")
print("MODEL LOADED SUCCESSFULLY")
print("================================")


# Test input
dummy_input = torch.randn(
    1,
    3,
    128,
    128
).to(device)


# Inference
with torch.no_grad():

    segmentation_output, classification_output = model(
        dummy_input
    )


print(
    "Input shape:",
    dummy_input.shape
)

print(
    "Segmentation output:",
    segmentation_output.shape
)

print(
    "Classification output:",
    classification_output.shape
)