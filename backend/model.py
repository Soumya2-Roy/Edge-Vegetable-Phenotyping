import torch
import torch.nn as nn


# ============================================================
# Utility
# ============================================================

def make_divisible(v, divisor=8):
    new_v = max(
        divisor,
        int(v + divisor / 2) // divisor * divisor
    )

    return new_v if new_v > 0.9 * v else new_v + divisor


# ============================================================
# Depthwise Separable CNN
# ============================================================

class DSCNN(nn.Module):

    def __init__(self, in_ch, out_ch, stride=1):

        super().__init__()

        self.conv = nn.Sequential(

            # Depthwise convolution
            nn.Conv2d(
                in_ch,
                in_ch,
                kernel_size=3,
                stride=stride,
                padding=1,
                groups=in_ch,
                bias=False
            ),

            nn.BatchNorm2d(in_ch),

            nn.LeakyReLU(
                0.15,
                inplace=True
            ),

            # Pointwise convolution
            nn.Conv2d(
                in_ch,
                out_ch,
                kernel_size=1,
                bias=False
            ),

            nn.BatchNorm2d(out_ch),

            nn.LeakyReLU(
                0.15,
                inplace=True
            )
        )

    def forward(self, x, return_features=False):

        return self.conv(x)


# ============================================================
# MobileTinyUNet
# ============================================================

class MobileTinyUNet(nn.Module):

    def __init__(
        self,
        num_labels=6,
        alpha=0.75
    ):

        super().__init__()

        # Feature channels
        f = [
            make_divisible(x * alpha)
            for x in [16, 32, 64, 64]
        ]

        # -------------------------
        # Encoder
        # -------------------------

        self.enc1 = DSCNN(
            3,
            f[0]
        )

        self.enc2 = DSCNN(
            f[0],
            f[1],
            stride=2
        )

        self.enc3 = DSCNN(
            f[1],
            f[2],
            stride=2
        )

        # -------------------------
        # Bottleneck
        # -------------------------

        self.bottleneck = DSCNN(
            f[2],
            f[3],
            stride=2
        )

        # -------------------------
        # Upsampling
        # -------------------------

        self.up = nn.Upsample(
            scale_factor=2,
            mode="bilinear",
            align_corners=True
        )

        # -------------------------
        # Decoder
        # -------------------------

        self.dec3 = DSCNN(
            f[3] + f[2],
            f[2]
        )

        self.dec2 = DSCNN(
            f[2] + f[1],
            f[1]
        )

        self.dec1 = DSCNN(
            f[1] + f[0],
            f[0]
        )

        # -------------------------
        # Segmentation Head
        # -------------------------

        self.final_seg = nn.Conv2d(
            f[0],
            1,
            kernel_size=1
        )

        # -------------------------
        # Classification Head
        # -------------------------

        self.final_cls = nn.Sequential(

            nn.AdaptiveAvgPool2d(1),

            nn.Flatten(),

            nn.Linear(
                f[3],
                num_labels
            )
        )

    # ========================================================
    # Forward
    # ========================================================

    def forward(self, x, return_features=False):

        # Encoder
        s1 = self.enc1(x)

        s2 = self.enc2(s1)

        s3 = self.enc3(s2)

        # Bottleneck
        b = self.bottleneck(s3)

        # Decoder
        d3 = self.dec3(
            torch.cat(
                [
                    self.up(b),
                    s3
                ],
                dim=1
            )
        )

        d2 = self.dec2(
            torch.cat(
                [
                    self.up(d3),
                    s2
                ],
                dim=1
            )
        )

        d1 = self.dec1(
            torch.cat(
                [
                    self.up(d2),
                    s1
                ],
                dim=1
            )
        )

        # Segmentation
        mask = self.final_seg(d1)

        # Classification
        classification = self.final_cls(b)

        if return_features:

            return mask, classification, b

        return mask, classification


# ============================================================
# Model Loader
# ============================================================

MODEL = None


def load_model(
    model_path="VegModel.pth",
    device=None
):

    global MODEL

    if device is None:

        device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

    # Create architecture
    model = MobileTinyUNet(
        num_labels=6,
        alpha=0.75
    )

    # Load trained weights
    checkpoint = torch.load(
        model_path,
        map_location=device
    )

    # Your notebook saved model.state_dict()
    model.load_state_dict(
        checkpoint
    )

    model.to(device)

    model.eval()

    MODEL = model

    print(
        f"Model loaded successfully on {device}"
    )

    return MODEL


def get_model():

    return MODEL