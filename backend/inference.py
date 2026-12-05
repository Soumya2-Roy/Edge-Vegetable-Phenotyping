import os
import time
import numpy as np
import torch
import cv2

from PIL import Image
from torchvision import transforms

from model import MobileTinyUNet
from preprocessing import refine_segmentation


# ============================================================
# MODEL CONFIGURATION
# ============================================================

MODEL_PATH = "VegModel.pth"

DEVICE = (
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)

NUM_CLASSES = 6

ALPHA = 0.75

IMAGE_SIZE = 128


# ============================================================
# LOAD MODEL
# ============================================================

print("Loading trained model...")


model = MobileTinyUNet(
    num_labels=NUM_CLASSES,
    alpha=ALPHA
)


checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE,
    weights_only=False
)


model.load_state_dict(
    checkpoint
)


model.to(
    DEVICE
)


model.eval()


print(
    f"Model loaded successfully on {DEVICE}"
)


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
    ),

    transforms.ToTensor()

])


# ============================================================
# CLASS NAMES
# ============================================================

CLASS_NAMES = [

    "Beans",

    "Beet",

    "Carrot",

    "Garlic",

    "Sweet potato",

    "Tomato"

]


# ============================================================
# TINY-CAM GENERATION
# ============================================================

def generate_tiny_cam(features, classification_layer, predicted_class):
    """
    Generate a class-specific CAM using forward-pass
    bottleneck activations and classification weights.

    No gradient backpropagation is used.
    """

    # Get bottleneck activations
    # Shape: [1, channels, height, width]
    activations = features[0]

    # Get classification weights
    weights = classification_layer.weight[predicted_class]

    # Calculate weighted channel activations
    cam = torch.sum(
        activations * weights[:, None, None],
        dim=0
    )

    # Retain positive responses
    cam = torch.relu(cam)

    # Convert to NumPy
    cam = cam.detach().cpu().numpy()

    # Normalize safely
    cam_min = cam.min()
    cam_max = cam.max()

    if cam_max - cam_min > 1e-8:
        cam = (cam - cam_min) / (cam_max - cam_min)
    else:
        cam = np.zeros_like(cam, dtype=np.float32)

    return cam.astype(np.float32)


# ============================================================
# INFERENCE FUNCTION
# ============================================================

def run_inference(
    image_path,
    result_folder,
    file_id
):

    # ========================================================
    # START TIMER
    # ========================================================

    start_time = time.perf_counter()


    # ========================================================
    # CREATE RESULT FOLDER
    # ========================================================

    os.makedirs(
        result_folder,
        exist_ok=True
    )


    # ========================================================
    # LOAD ORIGINAL IMAGE
    # ========================================================

    image = Image.open(
        image_path
    ).convert(
        "RGB"
    )


    original_width, original_height = (
        image.size
    )


    print(
        f"Original image size: "
        f"{original_width} x {original_height}"
    )


    # ========================================================
    # PREPROCESS IMAGE
    # ========================================================

    input_tensor = transform(
        image
    )


    input_tensor = input_tensor.unsqueeze(
        0
    )


    input_tensor = input_tensor.to(
        DEVICE
    )


    # ========================================================
    # MODEL INFERENCE
    # ========================================================

    # ========================================================
    # MODEL INFERENCE
    # ========================================================

    with torch.no_grad():


        segmentation_output, classification_output, features = model(
            input_tensor,
            return_features=True
        )


    # ========================================================
    # CLASSIFICATION
    # ========================================================

    probabilities = torch.softmax(
        classification_output,
        dim=1
    )


    predicted_class_index = torch.argmax(
        probabilities,
        dim=1
    ).item()


    confidence = probabilities[
        0,
        predicted_class_index
    ].item()


    # --------------------------------------------------------
    # SAFETY CHECK FOR CLASS INDEX
    # --------------------------------------------------------

    if (
        predicted_class_index >=
        len(CLASS_NAMES)
    ):

        predicted_class = "Unknown"

    else:

        predicted_class = CLASS_NAMES[
            predicted_class_index
        ]


    # ========================================================
    # GENERATE TINY-CAM
    # ========================================================

    tiny_cam = generate_tiny_cam(
        features,
        model.final_cls[2],
        predicted_class_index
    )
    

    # ========================================================
    # SAVE TINY-CAM HEATMAP
    # ========================================================

    tiny_cam_resized = cv2.resize(
        tiny_cam,
        (original_width, original_height),
        interpolation=cv2.INTER_CUBIC
    )

    heatmap_uint8 = np.uint8(
        np.clip(tiny_cam_resized, 0, 1) * 255
    )

    heatmap_color = cv2.applyColorMap(
        heatmap_uint8,
        cv2.COLORMAP_JET
    )

    tiny_cam_path = os.path.join(
        result_folder,
        f"{file_id}_tinycam.png"
    )

    cv2.imwrite(
        tiny_cam_path,
        heatmap_color
    )


    # ========================================================
    # SAVE TINY-CAM OVERLAY
    # ========================================================

    original_bgr = cv2.cvtColor(
        np.array(image),
        cv2.COLOR_RGB2BGR
    )

    tiny_cam_overlay = cv2.addWeighted(
        original_bgr,
        0.55,
        heatmap_color,
        0.45,
        0
    )

    tiny_cam_overlay_path = os.path.join(
        result_folder,
        f"{file_id}_tinycam_overlay.png"
    )

    cv2.imwrite(
        tiny_cam_overlay_path,
        tiny_cam_overlay
    )



    # ========================================================
    # SEGMENTATION
    # ========================================================

    segmentation_probability = torch.sigmoid(
        segmentation_output
    )


    # Compare both model polarities with image foreground evidence.
    # The previous fixed inverse threshold selected black borders.
    mask, segmentation_method, segmentation_status = refine_segmentation(
        image,
        segmentation_probability[0, 0].detach().cpu().numpy()
    )
    print(f"Segmentation: {segmentation_method} ({segmentation_status})")

    # ========================================================
    # CREATE 128x128 MASK
    # ========================================================

    mask_uint8 = (
        mask * 255
    ).astype(
        np.uint8
    )


    # ========================================================
    # SAVE ORIGINAL-SIZE MASK
    # ========================================================

    # Resize the predicted mask back to the
    # original image dimensions.

    mask_original_size = cv2.resize(

        mask_uint8,

        (
            original_width,
            original_height
        ),

        interpolation=cv2.INTER_NEAREST

    )


    # ========================================================
    # SAVE MASK
    # ========================================================

    mask_path = os.path.join(

        result_folder,

        f"{file_id}_mask.png"

    )


    Image.fromarray(
        mask_original_size
    ).save(
        mask_path
    )


    print(
        f"Mask saved: {mask_path}"
    )


    # ========================================================
    # CREATE OVERLAY
    # ========================================================

    # --------------------------------------------------------
    # Convert PIL image to OpenCV RGB array
    # --------------------------------------------------------

    original_rgb = np.array(
        image
    )


    # --------------------------------------------------------
    # Convert RGB -> BGR for OpenCV
    # --------------------------------------------------------

    original_bgr = cv2.cvtColor(

        original_rgb,

        cv2.COLOR_RGB2BGR

    )


    # --------------------------------------------------------
    # Create colored segmentation layer
    # --------------------------------------------------------

    overlay_color = np.zeros_like(
        original_bgr
    )


    # --------------------------------------------------------
    # Green segmentation region
    #
    # BGR format:
    # Blue  = 0
    # Green = 255
    # Red   = 0
    # --------------------------------------------------------

    overlay_color[:, :, 0] = 0

    overlay_color[:, :, 1] = 255

    overlay_color[:, :, 2] = 0


    # --------------------------------------------------------
    # Convert mask to boolean
    # --------------------------------------------------------

    foreground = (
        mask_original_size > 0
    )


    # --------------------------------------------------------
    # Create blended image
    # --------------------------------------------------------

    blended = cv2.addWeighted(

        original_bgr,

        0.65,

        overlay_color,

        0.35,

        0

    )


    # --------------------------------------------------------
    # Keep original pixels outside segmentation
    # --------------------------------------------------------

    overlay_image = np.where(

        foreground[:, :, np.newaxis],

        blended,

        original_bgr

    ).astype(
        np.uint8
    )


    # ========================================================
    # OPTIONAL: DRAW SEGMENTATION BOUNDARY
    # ========================================================

    contours, hierarchy = cv2.findContours(

        mask_original_size,

        cv2.RETR_EXTERNAL,

        cv2.CHAIN_APPROX_SIMPLE

    )


    # Draw boundary around detected region.

    cv2.drawContours(

        overlay_image,

        contours,

        -1,

        (0, 255, 0),

        2

    )


    # ========================================================
    # SAVE OVERLAY
    # ========================================================

    overlay_path = os.path.join(

        result_folder,

        f"{file_id}_overlay.png"

    )


    cv2.imwrite(

        overlay_path,

        overlay_image

    )


    print(
        f"Overlay saved: {overlay_path}"
    )


    # ========================================================
    # PHENOTYPING
    # ========================================================

    foreground_pixels = np.sum(
        mask > 0
    )


    total_pixels = mask.size


    vegetable_area_percentage = (

        foreground_pixels /

        total_pixels

    ) * 100


    # ========================================================
    # BOUNDING BOX
    # ========================================================

    rows, cols = np.where(
        mask > 0
    )


    if len(rows) > 0:

        min_row = rows.min()

        max_row = rows.max()

        min_col = cols.min()

        max_col = cols.max()


        object_height = (

            max_row -
            min_row +
            1

        )


        object_width = (

            max_col -
            min_col +
            1

        )


        shape_ratio = (

            object_width /
            object_height

            if object_height > 0

            else 0

        )


    else:

        object_width = 0

        object_height = 0

        shape_ratio = 0


    # ========================================================
    # PERFORMANCE
    # ========================================================

    inference_time = (

        time.perf_counter()
        -
        start_time

    )


    fps = (

        1.0 /
        inference_time

        if inference_time > 0

        else 0

    )


    # ========================================================
    # PRINT RESULTS
    # ========================================================

    print()
    print(
        "========================================"
    )

    print(
        "MODEL INFERENCE RESULT"
    )

    print(
        "========================================"
    )

    print(
        f"Prediction : {predicted_class}"
    )

    print(
        f"Confidence : "
        f"{confidence * 100:.2f}%"
    )

    print(
        f"Area       : "
        f"{vegetable_area_percentage:.2f}%"
    )

    print(
        f"Width      : "
        f"{object_width}px"
    )

    print(
        f"Height     : "
        f"{object_height}px"
    )

    print(
        f"Shape Ratio: "
        f"{shape_ratio:.2f}"
    )

    print(
        f"Time       : "
        f"{inference_time:.4f}s"
    )

    print(
        f"FPS        : "
        f"{fps:.2f}"
    )

    print(
        f"Device     : "
        f"{DEVICE}"
    )

    print(
        "========================================"
    )


    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {

        # ----------------------------------------------------
        # MODEL
        # ----------------------------------------------------

        "model_connected":
            True,


        # ----------------------------------------------------
        # CLASSIFICATION
        # ----------------------------------------------------

        "prediction":
            predicted_class,


        "class_index":
            predicted_class_index,


        "confidence":
            round(

                confidence * 100,

                2

            ),


        # ----------------------------------------------------
        # SEGMENTATION
        # ----------------------------------------------------

        "segmentation": {

            "mask":
                f"/results/{file_id}_mask.png",

            "overlay":
                f"/results/{file_id}_overlay.png",

            "method": segmentation_method,
            "status": segmentation_status

        },

        "explainability": {


            "method": "Tiny-CAM",

            "heatmap": f"/results/{file_id}_tinycam.png",

            "overlay": f"/results/{file_id}_tinycam_overlay.png",

            "activation_source": "Bottleneck",

            "backpropagation": False

        },

        # ----------------------------------------------------
        # PHENOTYPING
        # ----------------------------------------------------

        "phenotyping": {

            "vegetable_area":
                round(

                    float(
                        vegetable_area_percentage
                    ),

                    2

                ),


            "width":
                int(
                    object_width
                ),


            "height":
                int(
                    object_height
                ),


            "shape_ratio":
                round(

                    float(
                        shape_ratio
                    ),

                    2

                )

        },


        # ----------------------------------------------------
        # EDGE PERFORMANCE
        # ----------------------------------------------------

        "edge_performance": {

            "inference_time":
                round(

                    float(
                        inference_time
                    ),

                    4

                ),


            "fps":
                round(

                    float(
                        fps
                    ),

                    2

                ),


            "device":
                DEVICE

        },


        # ----------------------------------------------------
        # ORIGINAL IMAGE INFORMATION
        # ----------------------------------------------------

        "image": {

            "width":
                int(
                    original_width
                ),

            "height":
                int(
                    original_height
                )

        },


        # ----------------------------------------------------
        # MESSAGE
        # ----------------------------------------------------

        "message":
            "Model inference completed; segmentation is an estimate."

    }