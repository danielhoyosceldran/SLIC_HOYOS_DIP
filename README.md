# SLIC Superpixel Segmentation Project

This project implements the **SLIC (Simple Linear Iterative Clustering)** algorithm from scratch in Python for superpixel segmentation.  
Superpixels are perceptually meaningful atomic regions that simplify image complexity for various computer vision tasks like object recognition, tracking, and image compression.

## Features

- **SLIC Algorithm Implementation**  
    Core SLIC algorithm logic (initialization, assignment, update, post-processing) implemented from scratch.

- **CIELAB Color Space**  
    Utilizes the perceptually uniform CIELAB color space for accurate color distance calculations  
    *(with OpenCV used only for this conversion)*.

- **Customizable Parameters**  
    Allows setting the desired number of superpixels (`K`), compactness factor (`m`), and number of iterations.

- **Output Visualization**  
    Generates an image with superpixel boundaries drawn in black.

- **Basic UI (Tkinter)**  
    A simple graphical user interface to upload images, select existing ones, set parameters, and run the algorithm.

---

## Installation

To set up the project and install the necessary dependencies, follow these steps:

### 1. Project Structure

Ensure your project layout looks like this:

```plaintext
SLIC_HOYOS/
├── main.py
├── README.md
├── images/
│   └── results/
├── src/
│   ├── algorithms/
│   │   └── SLIC.py
│   └── ui/
│       └── Interface.py
└── .venv/
```

### 2. Install Dependencies

```bash
pip install numpy opencv-python Pillow
```

### 3. Start the Application

From the root directory:

```bash
python main.py
```

This will launch the graphical user interface.

---

## Test results

### Example Results

| Original | SLIC Result | Parameters |
|----------|-------------|------------|
| ![Aida](images/Aida.png) | ![Aida k=100 m=1](images/results/Aida_slic_k100_m1.png) | K=100, m=1 |
| | ![Aida k=100 m=10](images/results/Aida_slic_k100_m10.png) | K=100, m=10 |
| | ![Aida k=100 m=20](images/results/Tests/Aida_slic_k100_m20.png) | K=100, m=20 |
| | ![Aida k=100 m=40](images/results/Aida_slic_k100_m40.png) | K=100, m=40 |
| ![AidaRep](images/aidaRep.jpg) | ![AidaRep k=100 m=10](images/results/Tests/aidaRep_slic_k100_m10.png) | K=100, m=10 |
| | ![AidaRep k=100 m=20](images/results/Tests/aidaRep_slic_k100_m20.png) | K=100, m=20 |
| | ![AidaRep k=100 m=40](images/results/aidaRep_slic_k100_m40.png) | K=100, m=40 |
| | ![AidaRep k=300 m=10](images/results/Tests/aidaRep_slic_k300_m10.png) | K=300, m=10 |
| | ![AidaRep k=300 m=3](images/results/Tests/aidaRep_slic_k300_m3.png) | K=300, m=3 |
| | ![AidaRep k=300 m=40](images/results/Tests/aidaRep_slic_k300_m40.png) | K=300, m=40 |
| ![Dog](images/dog.jpg) | ![Dog k=100 m=10](images/results/dog_slic_k100_m10.png) | K=100, m=10 |
| | ![Dog k=100 m=20](images/results/Tests/dog_slic_k100_m20.png) | K=100, m=20 |
| | ![Dog k=100 m=40](images/results/dog_slic_k100_m40.png) | K=100, m=40 |
| | ![Dog k=50 m=10](images/results/Tests/dog_slic_k50_m10.png) | K=50, m=10 |
| ![Eye](images/eye.jpg) | ![Eye k=100 m=10](images/results/eye_slic_k100_m10.png) | K=100, m=10 |
| | ![Eye k=100 m=20](images/results/Tests/eye_slic_k100_m20.png) | K=100, m=20 |
| | ![Eye k=100 m=40](images/results/eye_slic_k100_m40.png) | K=100, m=40 |
| ![Fish](images/fish.jpg) | ![Fish k=100 m=10](images/results/fish_slic_k100_m10.png) | K=100, m=10 |
| | ![Fish k=300 m=10](images/results/fish_slic_k300_m10.png) | K=300, m=10 |
| | ![Fish k=300 m=40](images/results/fish_slic_k300_m40.png) | K=300, m=40 |
| ![Lake0](images/lake0.jpg) | ![Lake0 k=100 m=20](images/results/Tests/lake0_slic_k100_m20.png) | K=100, m=20 |
| | ![Lake0 k=200 m=10](images/results/lake0_slic_k200_m10.png) | K=200, m=10 |
| | ![Lake0 k=300 m=40](images/results/lake0_slic_k300_m40.png) | K=300, m=40 |
| ![Lake1](images/lake1.jpg) | ![Lake1 k=100 m=20](images/results/Tests/lake1_slic_k100_m20.png) | K=100, m=20 |
| | ![Lake1 k=4 m=1](images/results/Tests/lake1_slic_k4_m1.png) | K=4, m=1 |
| | ![Lake1 k=200 m=30](images/results/lake1_slic_k200_m30.png) | K=200, m=30 |
| ![Lizzard](images/lizzard.jpg) | ![Lizzard k=400 m=30](images/results/lizzard_slic_k400_m30.png) | K=400, m=30 |
| ![Palin](images/palin.jpg) | ![Palin k=100 m=10](images/results/Tests/palin_slic_k100_m10.png) | K=100, m=10 |
| | ![Palin k=10 m=40](images/results/Tests/palin_slic_k10_m40.png) | K=10, m=40 |
| | ![Palin k=400 m=30](images/results/palin_slic_k400_m30.png) | K=400, m=30 |
| ![Radames](images/Radames.png) | ![Radames k=100 m=10](images/results/Tests/Radames_slic_k100_m10.png) | K=100, m=10 |
| ![4GradientSquares](images/4GradientSquares.png) | ![4GradientSquares k=4 m=1](images/results/Tests/4GradientSquares_slic_k4_m1.png) | K=4, m=1 |
| | ![4GradientSquares k=4 m=5](images/results/Tests/4GradientSquares_slic_k4_m5.png) | K=4, m=5 |
| | ![4GradientSquares k=4 m=10](images/results/Tests/4GradientSquares_slic_k4_m10.png) | K=4, m=10 |
| | ![4GradientSquares k=4 m=40](images/results/Tests/4GradientSquares_slic_k4_m40.png) | K=4, m=40 |
| | ![4GradientSquares k=8 m=40](images/results/Tests/4GradientSquares_slic_k8_m40.png) | K=8, m=40 |
| | ![4GradientSquares k=14 m=10](images/results/Tests/4GradientSquares_slic_k14_m10.png) | K=14, m=10 |
| | ![4GradientSquares k=100 m=10](images/results/4GradientSquares_slic_k100_m10.png) | K=100, m=10 |
| ![4Intensities](images/4Intensities.png) | ![4Intensities k=100 m=10](images/results/4Intensities_slic_k100_m10.png) | K=100, m=10 |
| | ![4Intensities k=40 m=10](images/results/4Intensities_slic_k40_m10.png) | K=40, m=10 |
| | ![4Intensities k=40 m=40](images/results/4Intensities_slic_k40_m40.png) | K=40, m=40 |
| | ![4Intensities k=4 m=40](images/results/4Intensities_slic_k4_m40.png) | K=4, m=40 |
| | ![4Intensities k=4 m=5](images/results/Tests/4 intentities_slic_k4_m5.png) | K=4, m=5 |
| ![Church](images/church.jpg) | ![Church k=100 m=10](images/results/church_slic_k100_m10.png) | K=100, m=10 |
| | ![Church k=100 m=40](images/results/church_slic_k100_m40.png) | K=100, m=40 |
| ![Squares](images/squares.png) | ![Squares k=4 m=1](images/results/Tests/squares_slic_k4_m1.png) | K=4, m=1 |
| | ![Squares k=4 m=10](images/results/Tests/squares_slic_k4_m10.png) | K=4, m=10 |
| | ![Squares k=10 m=10](images/results/Tests/squares_slic_k10_m10.png) | K=10, m=10 |
| | ![Squares k=50 m=10](images/results/Tests/squares_slic_k50_m10.png) | K=50, m=10 |
| | ![Squares k=100 m=10](images/results/Tests/squares_slic_k100_m10.png) | K=100, m=10 |
| | ![Squares k=100 m=20](images/results/Tests/squares_slic_k100_m20.png) | K=100, m=20 |
| | ![Squares k=200 m=10](images/results/Tests/squares_slic_k200_m10.png) | K=200, m=10 |
