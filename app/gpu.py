"""
GPU Acceleration Module
Falls back to NumPy when CuPy/CUDA unavailable
"""
import numpy as np
from PIL import Image
from typing import Tuple, Optional
import time

# Try to import CuPy for GPU acceleration
try:
    import cupy as cp
    GPU_AVAILABLE = True
    xp = cp  # Use CuPy as array library
except ImportError:
    GPU_AVAILABLE = False
    xp = np  # Fallback to NumPy


def get_backend() -> str:
    """Return current compute backend"""
    return "cuda" if GPU_AVAILABLE else "cpu"


def to_array(img: Image.Image):
    """Convert PIL Image to array (GPU or CPU)"""
    arr = np.array(img)
    if GPU_AVAILABLE:
        return cp.asarray(arr)
    return arr


def to_image(arr) -> Image.Image:
    """Convert array back to PIL Image"""
    if GPU_AVAILABLE:
        arr = cp.asnumpy(arr)
    return Image.fromarray(arr.astype(np.uint8))


# --- GPU-Accelerated Filter Operations ---

def gpu_blur(img: Image.Image, radius: int = 5) -> Image.Image:
    """GPU-accelerated box blur using convolution"""
    arr = to_array(img.convert("RGBA"))
    
    # Create box kernel
    size = radius * 2 + 1
    kernel = xp.ones((size, size), dtype=xp.float32) / (size * size)
    
    # Apply to each channel
    result = xp.zeros_like(arr, dtype=xp.float32)
    for c in range(arr.shape[2]):
        channel = arr[:, :, c].astype(xp.float32)
        # Simple convolution (for demo - use scipy.ndimage for production)
        padded = xp.pad(channel, radius, mode='edge')
        for i in range(size):
            for j in range(size):
                result[:, :, c] += padded[i:i+arr.shape[0], j:j+arr.shape[1]] * kernel[i, j]
    
    return to_image(xp.clip(result, 0, 255))


def gpu_brightness(img: Image.Image, factor: float = 1.2) -> Image.Image:
    """GPU-accelerated brightness adjustment"""
    arr = to_array(img.convert("RGBA")).astype(xp.float32)
    
    # Adjust RGB channels, keep alpha
    arr[:, :, :3] = arr[:, :, :3] * factor
    arr = xp.clip(arr, 0, 255)
    
    return to_image(arr)


def gpu_contrast(img: Image.Image, factor: float = 1.5) -> Image.Image:
    """GPU-accelerated contrast adjustment"""
    arr = to_array(img.convert("RGBA")).astype(xp.float32)
    
    # Contrast around midpoint
    arr[:, :, :3] = (arr[:, :, :3] - 128) * factor + 128
    arr = xp.clip(arr, 0, 255)
    
    return to_image(arr)


def gpu_saturation(img: Image.Image, factor: float = 1.5) -> Image.Image:
    """GPU-accelerated saturation adjustment"""
    arr = to_array(img.convert("RGBA")).astype(xp.float32)
    
    # Calculate luminance
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    
    # Adjust saturation
    for c in range(3):
        arr[:, :, c] = lum + (arr[:, :, c] - lum) * factor
    
    arr = xp.clip(arr, 0, 255)
    return to_image(arr)


def gpu_grayscale(img: Image.Image) -> Image.Image:
    """GPU-accelerated grayscale conversion"""
    arr = to_array(img.convert("RGBA")).astype(xp.float32)
    
    # Weighted grayscale
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    
    arr[:, :, 0] = gray
    arr[:, :, 1] = gray
    arr[:, :, 2] = gray
    
    return to_image(arr)


def gpu_invert(img: Image.Image) -> Image.Image:
    """GPU-accelerated color inversion"""
    arr = to_array(img.convert("RGBA"))
    
    # Invert RGB, keep alpha
    result = arr.copy()
    result[:, :, :3] = 255 - arr[:, :, :3]
    
    return to_image(result)


def gpu_threshold(img: Image.Image, level: int = 128) -> Image.Image:
    """GPU-accelerated threshold"""
    arr = to_array(img.convert("RGBA")).astype(xp.float32)
    
    # Calculate luminance and threshold
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    binary = xp.where(lum > level, 255, 0).astype(xp.float32)
    
    arr[:, :, 0] = binary
    arr[:, :, 1] = binary
    arr[:, :, 2] = binary
    
    return to_image(arr)


# --- GPU-Accelerated Blend Modes ---

def gpu_blend_multiply(base, blend):
    """Multiply blend mode"""
    return (base.astype(xp.float32) * blend.astype(xp.float32) / 255).astype(xp.uint8)


def gpu_blend_screen(base, blend):
    """Screen blend mode"""
    return (255 - ((255 - base).astype(xp.float32) * (255 - blend).astype(xp.float32) / 255)).astype(xp.uint8)


def gpu_blend_overlay(base, blend):
    """Overlay blend mode"""
    result = xp.zeros_like(base, dtype=xp.float32)
    
    # Where base < 128: 2 * base * blend / 255
    mask = base < 128
    result = xp.where(mask, 
                      2 * base.astype(xp.float32) * blend.astype(xp.float32) / 255,
                      255 - 2 * (255 - base.astype(xp.float32)) * (255 - blend.astype(xp.float32)) / 255)
    
    return xp.clip(result, 0, 255).astype(xp.uint8)


def gpu_blend_add(base, blend):
    """Additive blend mode"""
    return xp.clip(base.astype(xp.float32) + blend.astype(xp.float32), 0, 255).astype(xp.uint8)


def gpu_blend_layers(base_img: Image.Image, blend_img: Image.Image, 
                     mode: str = "normal", opacity: float = 1.0) -> Image.Image:
    """GPU-accelerated layer blending"""
    base = to_array(base_img.convert("RGBA"))
    blend = to_array(blend_img.convert("RGBA"))
    
    # Ensure same size
    if base.shape != blend.shape:
        blend_img = blend_img.resize(base_img.size)
        blend = to_array(blend_img.convert("RGBA"))
    
    # Apply blend mode
    if mode == "multiply":
        result = gpu_blend_multiply(base[:, :, :3], blend[:, :, :3])
    elif mode == "screen":
        result = gpu_blend_screen(base[:, :, :3], blend[:, :, :3])
    elif mode == "overlay":
        result = gpu_blend_overlay(base[:, :, :3], blend[:, :, :3])
    elif mode == "add":
        result = gpu_blend_add(base[:, :, :3], blend[:, :, :3])
    else:
        # Normal blend
        result = blend[:, :, :3]
    
    # Apply opacity
    blend_alpha = blend[:, :, 3:4].astype(xp.float32) / 255 * opacity
    base_alpha = base[:, :, 3:4].astype(xp.float32) / 255
    
    # Alpha compositing
    out_alpha = blend_alpha + base_alpha * (1 - blend_alpha)
    
    out_rgb = xp.zeros_like(base[:, :, :3], dtype=xp.float32)
    for c in range(3):
        out_rgb[:, :, c] = (result[:, :, c].astype(xp.float32) * blend_alpha[:, :, 0] + 
                           base[:, :, c].astype(xp.float32) * base_alpha[:, :, 0] * (1 - blend_alpha[:, :, 0]))
        out_rgb[:, :, c] = xp.where(out_alpha[:, :, 0] > 0,
                                    out_rgb[:, :, c] / out_alpha[:, :, 0],
                                    0)
    
    # Combine
    final = xp.zeros_like(base)
    final[:, :, :3] = xp.clip(out_rgb, 0, 255).astype(xp.uint8)
    final[:, :, 3] = (out_alpha[:, :, 0] * 255).astype(xp.uint8)
    
    return to_image(final)


# --- Batch Processing ---

def batch_render(images: list, operation: str, **kwargs) -> list:
    """Process multiple images in batch (GPU-accelerated when available)"""
    start = time.time()
    
    ops = {
        "blur": gpu_blur,
        "brightness": gpu_brightness,
        "contrast": gpu_contrast,
        "saturation": gpu_saturation,
        "grayscale": gpu_grayscale,
        "invert": gpu_invert,
        "threshold": gpu_threshold,
    }
    
    if operation not in ops:
        raise ValueError(f"Unknown operation: {operation}")
    
    op_func = ops[operation]
    results = [op_func(img, **kwargs) for img in images]
    
    elapsed = time.time() - start
    return results, elapsed


def benchmark(img: Image.Image, iterations: int = 10) -> dict:
    """Benchmark GPU vs CPU performance"""
    import time
    
    results = {}
    
    for op_name, op_func in [
        ("blur", lambda i: gpu_blur(i, radius=3)),
        ("brightness", lambda i: gpu_brightness(i, factor=1.5)),
        ("grayscale", gpu_grayscale),
        ("invert", gpu_invert),
    ]:
        times = []
        for _ in range(iterations):
            start = time.time()
            _ = op_func(img)
            times.append(time.time() - start)
        
        results[op_name] = {
            "avg_ms": sum(times) / len(times) * 1000,
            "min_ms": min(times) * 1000,
            "max_ms": max(times) * 1000,
        }
    
    return {
        "backend": get_backend(),
        "image_size": img.size,
        "iterations": iterations,
        "operations": results
    }
