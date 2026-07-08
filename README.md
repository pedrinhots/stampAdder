# Intelligent Product Branding Seal Injector

A lightweight, high-performance Python automation pipeline powered by the **Pillow** library. This tool is designed for e-commerce and marketing teams to batch-inject branding seals (watermarks/stamps) onto product images with content-aware collision avoidance, resolution-independent scaling, and alpha-channel transparency preservation.

---

## 🚀 Key Features

* **Resolution-Independent Geometry:** No hardcoded pixel boundaries. The script dynamically calculates stamp sizing (~19.4%) and margins (~2.7%) relative to each asset's dimensions, ensuring visual consistency across varying resolutions.
* **Content-Aware Positioning:** Uses a fast, vectorized 1x1 downsampling heuristic to analyze the background color of the top-right corner. If a text banner or advertisement graphic is detected, the script automatically shifts the seal to the bottom-right corner to prevent overlaps.
* **True Alpha Compositing:** Implements `Image.alpha_composite` instead of basic pixel pasting. This preserves native transparent backgrounds on source PNGs without introducing black halos or edge artifacts.
* **Smart Format Fail-Safes:** Seamlessly handles multi-format batches (PNG, JPG, JPEG). Since JPEGs do not support transparency, the pipeline automatically merges transparent compositions onto clean white canvas backdrops rather than breaking or defaulting to black.
* **Vectorized Opacity Control:** Adjust stamp opacity seamlessly (e.g., 75% for a subtle watermark blend) utilizing native C-optimized Pillow methods instead of slow Python loops.
* **Clean Build Pipeline:** Incorporates automated workspace cleansing (`shutil.rmtree`) at runtime to wipe legacy artifacts from the output directory before generating new assets.

---

## 📁 Repository Structure

Your project directory should look like this:

```text
├── stampAdder.py      # Main automation pipeline script
├── selo_gelado_stampAdder.png  # Your branding stamp/seal asset (PNG with alpha channel)
├── fotos_originais_stampAdder/ # Source directory containing raw product images
└── fotos_com_selo_stampAdder/  # Automatically generated output directory