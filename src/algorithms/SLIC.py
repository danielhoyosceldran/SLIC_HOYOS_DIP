import numpy as np
import cv2
from PIL import Image
import os
import math

class SLIC:
    """
    Implements the Simple Linear Iterative Clustering (SLIC) algorithm for superpixel segmentation.
    """
    def __init__(self):
        # Image properties
        self.image_rgb = None
        self.image_lab = None
        self.image_width = 0
        self.image_height = 0
        self.num_pixels = 0

        # SLIC parameters
        self.k_superpixels = 0
        self.S_grid_interval = 0
        self.m_compactness = 0
        self.num_iterations = 0

        # Clustering data
        self.cluster_centers = [] # [l, a, b, x, y] for each center
        self.pixel_labels = None  # Superpixel ID for each pixel
        self.pixel_distances = None # Min distance for each pixel

    def _rgb_to_cielab(self, image_path):
        """
        Converts an RGB image to the CIELAB color space.
        
        Args:
            image_path (str): The path to the input image.

        Returns:
            np.ndarray: The image in CIELAB color space.
        """
        # Read the image in BGR format
        img_bgr = cv2.imread(image_path)
        if img_bgr is None:
            raise FileNotFoundError(f"Error: Could not load image from {image_path}")
        # Convert BGR to RGB
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        # Convert RGB to CIELAB
        img_lab = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2LAB)
        return img_lab

    def _initialize_clusters(self):
        """
        Initializes the cluster centers by placing them on a regular grid.
        The initial position is then moved to the pixel with the lowest gradient
        in a 3x3 neighborhood to avoid placing centers on edges.
        """
        # Calculate the grid interval S for placing cluster centers
        self.S_grid_interval = int(math.sqrt(self.num_pixels / self.k_superpixels))
        
        # Initial grid coordinates for cluster centers
        initial_grid_coords = []
        # Iterate over the image dimensions to create a grid of potential cluster center locations
        for grid_row in range(self.S_grid_interval // 2, self.image_height, self.S_grid_interval):
            for grid_col in range(self.S_grid_interval // 2, self.image_width, self.S_grid_interval):
                initial_grid_coords.append((grid_row, grid_col))

        self.cluster_centers = []
        
        # Calculate the gradient magnitude of the L channel in CIELAB color space
        # This is used to find more suitable initial cluster center positions
        l_channel = self.image_lab[:, :, 0].astype(np.float32)
        gradient_x = np.zeros_like(l_channel)
        gradient_y = np.zeros_like(l_channel)
        gradient_x[:, 1:-1] = l_channel[:, 2:] - l_channel[:, :-2]
        gradient_y[1:-1, :] = l_channel[2:, :] - l_channel[:-2, :]
        gradient_magnitude = np.sqrt(gradient_x**2 + gradient_y**2)
        
        # Find the best seed for each grid cell based on the gradient magnitude
        for current_grid_row, current_grid_col in initial_grid_coords:
            min_grad = float('inf')
            best_seed_row, best_seed_col = current_grid_row, current_grid_col

            # Define the neighborhood of the current grid cell
            # Search for the pixel with the lowest gradient magnitude in a 3x3 window
            neighbor_row_start = max(0, current_grid_row - 1)
            neighbor_row_end = min(self.image_height, current_grid_row + 2)
            neighbor_col_start = max(0, current_grid_col - 1)
            neighbor_col_end = min(self.image_width, current_grid_col + 2)

            # Iterate through the neighborhood to find the pixel with the minimum gradient magnitude
            # When found, assign it as the best seed for the current cluster center
            for neighbor_row in range(neighbor_row_start, neighbor_row_end):
                for neighbor_col in range(neighbor_col_start, neighbor_col_end):
                    if gradient_magnitude[neighbor_row, neighbor_col] < min_grad:
                        min_grad = gradient_magnitude[neighbor_row, neighbor_col]
                        best_seed_row, best_seed_col = neighbor_row, neighbor_col
            
            # Get the CIELAB color values of the best seed pixel
            center_l, center_a, center_b = self.image_lab[best_seed_row, best_seed_col]
            # Store the cluster center as [L, a, b, x, y]
            self.cluster_centers.append(np.array([center_l, center_a, center_b, float(best_seed_col), float(best_seed_row)]))

        self.cluster_centers = np.array(self.cluster_centers, dtype=np.float32)

        # Initialize data structures for pixel assignments
        self.pixel_labels = -np.ones((self.image_height, self.image_width), dtype=np.int32)
        self.pixel_distances = np.full((self.image_height, self.image_width), np.inf, dtype=np.float32)

    def _assign_pixels(self):
        """
        Assigns each pixel to the nearest cluster center based on a combined distance metric.
        The search is limited to a 2S x 2S square region around each cluster center.
        """
        # Reset pixel distances for a new assignment
        self.pixel_distances.fill(np.inf)

        # Iterate through each cluster center
        for k_idx, current_cluster_center in enumerate(self.cluster_centers):
            l_k, a_k, b_k, x_k, y_k = current_cluster_center

            # Define the search area (2S x 2S grid) around the cluster center
            pixel_row_search_start = max(0, int(y_k - self.S_grid_interval))
            pixel_row_search_end = min(self.image_height, int(y_k + self.S_grid_interval))
            pixel_col_search_start = max(0, int(x_k - self.S_grid_interval))
            pixel_col_search_end = min(self.image_width, int(x_k + self.S_grid_interval))

            # Iterate through all pixels within the search area
            for pixel_row in range(pixel_row_search_start, pixel_row_search_end):
                for pixel_col in range(pixel_col_search_start, pixel_col_search_end):
                    pixel_l, pixel_a, pixel_b = self.image_lab[pixel_row, pixel_col]

                    # Calculate the color distance (d_c) in CIELAB space
                    d_c = math.sqrt((l_k - pixel_l)**2 + (a_k - pixel_a)**2 + (b_k - pixel_b)**2)
                    # Calculate the spatial distance (d_s)
                    d_s = math.sqrt((x_k - pixel_col)**2 + (y_k - pixel_row)**2)
                    
                    # Calculate the combined distance (D) using the SLIC formula
                    D = math.sqrt(d_c**2 + (d_s / self.S_grid_interval)**2 * self.m_compactness**2)

                    # Update the pixel's label if the new distance is smaller
                    if D < self.pixel_distances[pixel_row, pixel_col]:
                        self.pixel_distances[pixel_row, pixel_col] = D
                        self.pixel_labels[pixel_row, pixel_col] = k_idx

    def _update_clusters(self):
        """
        Recalculates the cluster centers as the mean of all pixels belonging to them.
        Returns the total residual error (movement of cluster centers)
        """
        new_cluster_centers = np.zeros_like(self.cluster_centers, dtype=np.float32)
        pixel_counts = np.zeros(len(self.cluster_centers), dtype=np.int32)

        # Sum the color and spatial values for each pixel in its assigned cluster
        for pixel_row in range(self.image_height):
            for pixel_col in range(self.image_width):
                cluster_id = self.pixel_labels[pixel_row, pixel_col]
                if cluster_id != -1:
                    pixel_l, pixel_a, pixel_b = self.image_lab[pixel_row, pixel_col]
                    new_cluster_centers[cluster_id, 0] += pixel_l
                    new_cluster_centers[cluster_id, 1] += pixel_a
                    new_cluster_centers[cluster_id, 2] += pixel_b
                    new_cluster_centers[cluster_id, 3] += pixel_col
                    new_cluster_centers[cluster_id, 4] += pixel_row
                    pixel_counts[cluster_id] += 1
        
        # Calculate the new mean for each cluster and update the center position
        for k_idx in range(len(self.cluster_centers)):
            if pixel_counts[k_idx] > 0:
                new_center_l = new_cluster_centers[k_idx, 0] / pixel_counts[k_idx]
                new_center_a = new_cluster_centers[k_idx, 1] / pixel_counts[k_idx]
                new_center_b = new_cluster_centers[k_idx, 2] / pixel_counts[k_idx]
                new_center_x = new_cluster_centers[k_idx, 3] / pixel_counts[k_idx]
                new_center_y = new_cluster_centers[k_idx, 4] / pixel_counts[k_idx]

                # Update the cluster center
                self.cluster_centers[k_idx] = np.array([new_center_l, new_center_a, new_center_b, new_center_x, new_center_y])

    def _enforce_connectivity(self):
        """
        Enforces connectivity by identifying disconnected pixel regions (orphans)
        and reassigning them to the nearest appropriate cluster center.
        """
        final_connected_labels = np.full_like(self.pixel_labels, -1, dtype=np.int32)
        has_been_visited = np.zeros((self.image_height, self.image_width), dtype=bool)
        current_component_id = 0

        # Map to store components grouped by original superpixel label
        component_map = {}

        for row in range(self.image_height):
            for col in range(self.image_width):
                if has_been_visited[row, col]:
                    continue
                if self.pixel_labels[row, col] == -1:
                    print(f"Warning: Pixel at ({row}, {col}) is unassigned. Skipping.")
                original_label = self.pixel_labels[row, col]
                pixel_queue = [(row, col)]
                has_been_visited[row, col] = True
                current_region = [(row, col)]

                # Perform BFS to find all connected pixels with the same label
                head = 0
                while head < len(pixel_queue):
                    current_row, current_col = pixel_queue[head]
                    head += 1
                    final_connected_labels[current_row, current_col] = current_component_id

                    # Explore 8-connected neighboring pixels
                    for delta_row in [-1, 0, 1]:
                        for delta_col in [-1, 0, 1]:
                            if delta_row == 0 and delta_col == 0:
                                continue
                            neighbor_y = current_row + delta_row
                            neighbor_x = current_col + delta_col
                            if (0 <= neighbor_y < self.image_height and 0 <= neighbor_x < self.image_width and
                                not has_been_visited[neighbor_y, neighbor_x] and
                                self.pixel_labels[neighbor_y, neighbor_x] == original_label):
                                has_been_visited[neighbor_y, neighbor_x] = True
                                pixel_queue.append((neighbor_y, neighbor_x))
                                current_region.append((neighbor_y, neighbor_x))

                # Store this component under its original superpixel label
                if original_label not in component_map:
                    component_map[original_label] = []
                component_map[original_label].append(current_region)

                current_component_id += 1

        # Reassign orphaned regions (components other than the largest one per label)
        for label, components in component_map.items():
            if len(components) <= 1:
                continue
            # Identify the largest region (assumed main component)
            largest_component = max(components, key=len)

            for region in components:
                if region == largest_component:
                    continue
                # Reassign orphaned region to nearest cluster center
                for y, x in region:
                    best_label = -1
                    best_dist = float('inf')
                    for idx, center in enumerate(self.cluster_centers):
                        cx, cy = center[3], center[4]
                        dist = (cx - x) ** 2 + (cy - y) ** 2
                        if dist < best_dist:
                            best_dist = dist
                            best_label = idx
                    self.pixel_labels[y, x] = best_label


    def _save_result(self, original_image_path):
        """
        Saves the resulting image with superpixel boundaries drawn in black.
        """
        output_image_rgb = self.image_rgb.copy()

        # Iterate through all pixels to identify boundaries
        for r in range(self.image_height):
            for c in range(self.image_width):
                current_label = self.pixel_labels[r, c]
                is_boundary = False
                
                # Check 4-connected neighbors for a different label
                for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.image_height and 0 <= nc < self.image_width:
                        if self.pixel_labels[nr, nc] != current_label:
                            is_boundary = True
                            break
                
                # If the pixel is a boundary, set its color to black
                if is_boundary:
                    output_image_rgb[r, c] = [0, 0, 0]

        # Define the output directory and filename
        results_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'images', 'results'))
        os.makedirs(results_dir, exist_ok=True)

        base_name = os.path.basename(original_image_path)
        name_without_ext = os.path.splitext(base_name)[0]
        output_filename = f"{name_without_ext}_slic_k{self.k_superpixels}_m{self.m_compactness}.png"
        output_path = os.path.join(results_dir, output_filename)

        # Save the image using PIL
        img_pil_output = Image.fromarray(output_image_rgb.astype(np.uint8))
        img_pil_output.save(output_path)

    def run(self, image_path, k_superpixels, m_compactness=10, num_iterations=10):
        """
        Main function to run the SLIC algorithm.
        
        Args:
            image_path (str): Path to the image to be segmented.
            k_superpixels (int): The desired number of superpixels.
            m_compactness (int): The compactness factor (m). Higher values lead to more compact,
                                 regularly shaped superpixels.
            num_iterations (int): The number of iterations for the clustering process.
        """
        # Set the SLIC parameters
        self.k_superpixels = k_superpixels
        self.m_compactness = m_compactness
        self.num_iterations = num_iterations

        # Load the image and convert it to CIELAB color space
        self.image_rgb = np.array(Image.open(image_path).convert('RGB'))
        self.image_lab = self._rgb_to_cielab(image_path)
        self.image_height, self.image_width, _ = self.image_lab.shape
        self.num_pixels = self.image_height * self.image_width
        
        # Initialize cluster centers
        self._initialize_clusters()

        # Perform the iterative clustering process
        for i in range(self.num_iterations):
            # Assign pixels to the nearest cluster centers
            self._assign_pixels()
            # Update the cluster centers
            self._update_clusters()
        
        # Enforce connectivity to ensure all superpixels are contiguous
        self._enforce_connectivity()

        # Save the final result image with superpixel boundaries
        self._save_result(image_path)