# Qwen Image Layered Automated Workflow

## Overview
This is a fully automated ComfyUI workflow for **Qwen-Image Layered** generation with intelligent image resolution detection and scaling. The workflow automatically detects the optimal Qwen-Image resolution that matches your input image's aspect ratio, scales the image appropriately, and generates high-quality outputs using the Qwen-Image Layered model.

## Features

### 🎯 Automatic Resolution Detection
- Uses the **Nearest Qwen Resolution** node to intelligently detect the best Qwen-Image preset for your input
- Automatically matches vertical (9:16, 2:3, 3:4), square (1:1), and horizontal (16:9, 3:2, 4:3) aspect ratios
- Ensures stable generation without artifacts by respecting Qwen's official training resolutions

### 🖼️ Smart Image Scaling
- Automatically scales input images to the detected optimal resolution
- Maintains aspect ratio while fitting to Qwen-recommended dimensions
- Supports variable input sizes (the workflow handles the conversion automatically)

### 🎨 Multi-Layer Generation
- Integrates Qwen Image Layered model for advanced composition
- Configurable layer count (1-5 layers) for creative flexibility
- Fine-tuned prompts for consistent character generation

### 📝 Automatic Image Captioning
- Uses Florence2 vision model to automatically generate image descriptions
- Captions are fed into the generation prompt for better quality control
- Eliminates the need for manual prompt writing

### ⚡ Optimized for Quality
- Uses official Qwen-Image recommended resolutions (~1-2 megapixels)
- 32-pixel multiple alignment for efficient diffusion processing
- Tested on Qwen Image Layered FP8 (memory efficient)

## Workflow Components

### Input Stage
- **LoadImage**: Load your reference image
- **Nearest Qwen Resolution**: Automatically detects optimal resolution and outputs width/height integers

### Processing Pipeline
- **ImageScale**: Scales image to detected Qwen resolution
- **Florence2**: Analyzes image and generates descriptive captions
- **CLIP Text Encode**: Combines user prompts with auto-generated captions
- **KSampler**: Generates variations using Qwen Image Layered
- **VAEDecode**: Converts latent to final image

### Output Stage
- **SaveImage**: Saves the generated output

## Installation Requirements

### Required Models
- `qwen_image_layered_fp8.safetensors` - Qwen Image Layered diffusion model (FP8 quantized)
- `qwen_2.5_vl_7b_fp8_scaled.safetensors` - Vision-Language model for understanding
- `qwen_image_layered_vae.safetensors` - VAE for latent encoding/decoding
- Florence2 vision model (auto-downloaded on first use)

### Required ComfyUI Extensions
- `comfyui-florence2` - For automatic image captioning
- `ComfyUI-nearest-qwen-resolution` - For intelligent resolution detection

## Usage Guide

1. **Load Your Image**: Click the LoadImage node and select your input image
2. **Adjust Prompts**: Modify the positive/negative prompts in CLIP Text Encode nodes
3. **Configure Generation**:
   - Seed: Use "randomize" for varied outputs or set a fixed seed for reproducibility
   - Steps: Higher steps (20-50) improve quality but take longer
   - CFG Scale: Controls adherence to prompts (2.5 recommended as baseline)
4. **Set Layer Count**: Adjust the "length" parameter (see note in workflow)
5. **Generate**: Queue the workflow and let ComfyUI handle the rest

## Workflow Flow Diagram

```
LoadImage 
   ↓
[Nearest Qwen Resolution] ← Auto-detects optimal size
   ├→ Width/Height integers
   │
   ├→ ImageScale (scales to detected resolution)
   │
   └→ Florence2 (auto-captions image)
       ↓
   CLIPTextEncode (combines prompts + caption)
       ↓
   KSampler (generates with Qwen Layered)
       ↓
   VAEDecode (latent → image)
       ↓
   SaveImage (output)
```

## Pro Tips

- **Aspect Ratio Sensitivity**: The workflow respects your input's aspect ratio. Vertical images get vertical presets, horizontal get horizontal presets, etc.
- **Prompt Engineering**: Combine detailed descriptions with the auto-generated captions for best results
- **Quality vs Speed**: Increase steps for higher quality; reduce for faster iterations
- **Layer Experimentation**: Test different layer counts (1-5) to see which style you prefer
- **Seed Management**: Use randomize for exploration; fix seed when refining specific outputs

## Supported Resolutions

The workflow automatically selects from these Qwen-Image official presets:

| Aspect Ratio | Width × Height |
|-------------|----------------|
| 9:16 (Vertical) | 928 × 1664 |
| 2:3 (Vertical) | 1056 × 1584 |
| 3:4 (Vertical) | 1140 × 1472 |
| 1:1 (Square) | 1328 × 1328 |
| 16:9 (Wide) | 1664 × 928 |
| 3:2 (Wide) | 1584 × 1056 |
| 4:3 (Wide) | 1472 × 1140 |

## Troubleshooting

**Issue**: "CUDA out of memory"
- Reduce batch size in sampler settings
- Use FP8 quantized models (already included)

**Issue**: "Model not found"
- Ensure all required models are in your `ComfyUI/models/` directory
- Florence2 model auto-downloads (~1GB) on first run

**Issue**: "Wrong aspect ratio in output"
- Check that input image and detected resolution in nearest-qwen node match
- Verify image actually uploaded correctly in LoadImage node

## License & Credits

- **Nearest Qwen Resolution Node**: ComfyUI-nearest-qwen-resolution (MIT License)
- **Qwen Image Layered Model**: Alibaba Cloud (check model license)
- **Florence2**: Microsoft (check model license)

## Support

For issues with the Nearest Qwen Resolution node, refer to the project repository.

Enjoy generating amazing images with Qwen! 🎨✨
