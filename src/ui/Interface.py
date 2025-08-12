# src/ui/Interface.py

import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from PIL import Image, ImageTk
import os
# Ensure this import path is correct based on your sys.path setup
# (e.g., if main.py adds 'src' to path, it's 'algorithms.SLIC')
from algorithms.SLIC import SLIC 
import sys # Needed for sys.path manipulation if running directly

# --- Path setup for direct execution (if not run via main.py) ---
# This block is for convenience if you run Interface.py directly.
# If you run via a main.py at the project root that handles sys.path,
# you can remove this block.
if __name__ == "__main__" or "src.ui.Interface" in sys.modules: # Check if run directly or as a module
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
# --- End Path setup ---


class Interface:
    def __init__(self, root):
        """
        Initialize the main interface window.
        """
        self.root = root
        self.root.title("SLIC Image Segmentation")
        self.root.geometry("800x700") # Increased size to accommodate new controls

        # Directory to save uploaded images
        # Adjusted path to be relative to project root if using sys.path setup
        self.images_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'images'))
        os.makedirs(self.images_dir, exist_ok=True)

        # Selected image path
        self.selected_image_path = None

        # UI Elements
        self.create_widgets()

    def create_widgets(self):
        """
        Create and place all widgets in the window.
        """
        # --- Image Selection Frame ---
        image_frame = ttk.LabelFrame(self.root, text="Image Selection")
        image_frame.pack(pady=10, padx=10, fill="x")

        self.upload_btn = ttk.Button(image_frame, text="Upload Image", command=self.upload_image)
        self.upload_btn.pack(side="left", padx=5, pady=5)

        self.select_btn = ttk.Button(image_frame, text="Select Existing Image", command=self.select_image)
        self.select_btn.pack(side="left", padx=5, pady=5)

        self.image_label = ttk.Label(image_frame, text="No image selected")
        self.image_label.pack(side="left", padx=10, pady=5)

        # --- SLIC Parameters Frame ---
        params_frame = ttk.LabelFrame(self.root, text="SLIC Parameters")
        params_frame.pack(pady=10, padx=10, fill="x")

        # K (Number of Superpixels)
        ttk.Label(params_frame, text="Number of Superpixels (K):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.k_entry = ttk.Entry(params_frame)
        self.k_entry.insert(0, "100") # Default value
        self.k_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        # m (Compactness)
        ttk.Label(params_frame, text="Compactness (m). Recomended values from 1 to 40:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.m_entry = ttk.Entry(params_frame)
        self.m_entry.insert(0, "10") # Default value
        self.m_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Number of Iterations
        ttk.Label(params_frame, text="Iterations. Reference paper ensure that 10 are enough:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.iter_entry = ttk.Entry(params_frame)
        self.iter_entry.insert(0, "10") # Default value
        self.iter_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        params_frame.grid_columnconfigure(1, weight=1) # Allow entry widgets to expand

        # --- Run Button ---
        self.slic_btn = ttk.Button(self.root, text="Run SLIC Algorithm", command=self.run_slic)
        self.slic_btn.pack(pady=15)

        # --- Image Display Canvas ---
        self.canvas = tk.Canvas(self.root, width=512, height=384, bg="lightgray", relief="sunken", borderwidth=2)
        self.canvas.pack(pady=10, padx=10, fill="both", expand=True)
        self.canvas_image_id = None # To keep track of the image on canvas

    def upload_image(self):
        """
        Open file dialog to upload an image and save it to the images directory.
        """
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff")]
        )
        if file_path:
            filename = os.path.basename(file_path)
            dest_path = os.path.join(self.images_dir, filename)
            
            try:
                # Copy the file to images directory
                with open(file_path, 'rb') as src, open(dest_path, 'wb') as dst:
                    dst.write(src.read())
                self.selected_image_path = dest_path
                self.image_label.config(text=f"Selected: {filename}")
                self.display_image(dest_path)
                messagebox.showinfo("Success", f"Image uploaded and selected: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to upload image: {e}")

    def select_image(self):
        """
        Ask the user to select an image from the images directory.
        """
        images = [f for f in os.listdir(self.images_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff'))]
        if not images:
            messagebox.showwarning("No Images", "No images found in the images directory. Please upload one first.")
            return

        # Create a new window to select image
        select_win = tk.Toplevel(self.root)
        select_win.title("Select Image")
        select_win.transient(self.root) # Make it appear on top of the main window
        select_win.grab_set() # Disable interaction with the main window until this one is closed

        tk.Label(select_win, text="Choose an image from the 'images' directory:").pack(pady=5)
        
        # Use a Listbox to display available images
        img_listbox = tk.Listbox(select_win, height=10, selectmode=tk.SINGLE)
        for img_name in images:
            img_listbox.insert(tk.END, img_name)
        img_listbox.pack(pady=5, padx=10, fill="both", expand=True)

        def confirm_selection():
            selection_indices = img_listbox.curselection()
            if selection_indices:
                filename = img_listbox.get(selection_indices[0])
                self.selected_image_path = os.path.join(self.images_dir, filename)
                self.image_label.config(text=f"Selected: {filename}")
                self.display_image(self.selected_image_path)
                select_win.destroy()
            else:
                messagebox.showwarning("No Selection", "Please select an image from the list.")

        select_btn = ttk.Button(select_win, text="Select", command=confirm_selection)
        select_btn.pack(pady=5)
        
        self.root.wait_window(select_win) # Wait for select_win to close

    def run_slic(self):
        """
        Run the SLIC algorithm on the selected image with user-defined parameters.
        """
        if not self.selected_image_path:
            messagebox.showwarning("No Image", "Please select an image first.")
            return
        
        try:
            # Get parameters from entry widgets
            k_val = int(self.k_entry.get())
            m_val = int(self.m_entry.get())
            iter_val = int(self.iter_entry.get())

            if k_val <= 0 or m_val <= 0 or iter_val <= 0:
                raise ValueError("Parameters (K, m, Iterations) must be positive integers.")

            slic_algo = SLIC()
            # Pass all required parameters to the run method
            slic_algo.run(self.selected_image_path, k_superpixels=k_val, m_compactness=m_val, num_iterations=iter_val)
            
            messagebox.showinfo("Success", "SLIC algorithm applied successfully. Check the 'images/results' folder for the output.")
            
            # Optionally display the result image
            # Construct the expected output path
            base_name = os.path.basename(self.selected_image_path)
            name_without_ext = os.path.splitext(base_name)[0]
            output_filename = f"{name_without_ext}_slic_k{k_val}_m{m_val}.png"
            output_path = os.path.join(self.images_dir, 'results', output_filename)
            
            if os.path.exists(output_path):
                self.display_image(output_path) # Display the segmented image
            else:
                messagebox.showwarning("Output Not Found", "Result image not found. Check console for errors.")

        except ValueError as ve:
            messagebox.showerror("Invalid Input", f"Please enter valid numbers for parameters: {ve}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to run SLIC: {e}")

    def display_image(self, image_path):
        """
        Display a thumbnail of the selected image on the canvas, scaling it to fit.
        """
        img = Image.open(image_path)
        
        # Calculate aspect ratio and resize to fit canvas
        canvas_width = self.canvas.winfo_width() if self.canvas.winfo_width() > 1 else 512
        canvas_height = self.canvas.winfo_height() if self.canvas.winfo_height() > 1 else 384
        
        img.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS) # Use LANCZOS for high quality downsampling
        
        # Center the image on the canvas
        img_width, img_height = img.size
        x_pos = (canvas_width - img_width) // 2
        y_pos = (canvas_height - img_height) // 2

        self.img_tk = ImageTk.PhotoImage(img)
        self.canvas.delete("all")
        self.canvas_image_id = self.canvas.create_image(x_pos, y_pos, anchor="nw", image=self.img_tk)
        self.canvas.config(scrollregion=self.canvas.bbox(tk.ALL)) # Adjust scroll region if needed

# Run the interface if this file is executed directly (for testing UI)
if __name__ == "__main__":
    # This block is for testing the UI functionality independently.
    # For full project execution, you should run main.py at the project root.
    root = tk.Tk()
    app = Interface(root)
    print("UI initialized. Please upload/select an image and run SLIC.")
    root.mainloop()