from inference import run_inference


# ==============================
# TEST IMAGE CONFIGURATION
# ==============================

IMAGE_PATH = "test_image.jpg"
RESULT_FOLDER = "results"
FILE_ID = "test_001"


# ==============================
# RUN REAL IMAGE INFERENCE
# ==============================

print("================================")
print("REAL IMAGE INFERENCE TEST")
print("================================")

result = run_inference(
    IMAGE_PATH,
    RESULT_FOLDER,
    FILE_ID
)


# ==============================
# DISPLAY RESULTS
# ==============================

print()

print("Prediction:")
print(result["prediction"])

print()

print("Confidence:")
print(result["confidence"], "%")

print()

print("Segmentation:")
print(result["segmentation"])

print()

print("Phenotyping:")
print(result["phenotyping"])

print()

print("Edge Performance:")
print(result["edge_performance"])

print()

print("================================")
print("INFERENCE COMPLETED")
print("================================")