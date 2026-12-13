# Trained Model Artifacts Directory

This folder is reserved for placing trained machine learning model weights.

## Instructions for Member 2 (Model Training & Integration):

1. **Accepted Formats:**
   - **ONNX (`.onnx`):** Recommended for cross-platform CPU/GPU inference.
     - Filenames: `skin_model.onnx`, `hair_model.onnx`
   - **PyTorch TorchScript (`.pt` or `.pth`):**
     - Filenames: `skin_model.pt`, `hair_model.pt`
   - **TensorFlow / Keras (`.h5` or SavedModel):**
     - Filenames: `skin_model.h5`, `hair_model.h5`

2. **Model Input Specification:**
   - Tensor Shape: `[Batch_Size, 3, 224, 224]` (or `[Batch_Size, 224, 224, 3]`)
   - Channel Order: RGB
   - Normalization: ImageNet standard (Mean: `[0.485, 0.456, 0.406]`, Std: `[0.229, 0.224, 0.225]`)

3. **Model Output Specification:**
   - **Skin Model:** Multi-label sigmoid output with **11 class confidence scores** between 0.0 and 1.0 matching `labels.py:SKIN_CLASSES`.
   - **Hair Model:** Multi-output predictions with **7 condition confidence scores** between 0.0 and 1.0 matching `labels.py:HAIR_CLASSES`.

4. **Automatic Fallback:**
   - When no trained weights are present in this directory, the application automatically uses the verified Computer Vision inference baseline. The backend will never crash or fail to startup.
