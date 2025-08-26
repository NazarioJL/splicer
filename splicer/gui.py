"""
Enhanced GUI interface for the image splicer using tkinter.

This module provides a complete graphical user interface for image splicing
with thumbnails, real-time preview, detailed splice information, and save functionality.
"""

import tkinter as tk

from tkinter import filedialog
from tkinter import messagebox
from tkinter import ttk

from PIL import Image
from PIL import ImageTk

from splicer.core import CropType
from splicer.core import calculate_splice_info
from splicer.core import get_image_info
from splicer.core import splice
from splicer.gui_utils import ImageThumbnailFrame
from splicer.gui_utils import format_splice_info


class SplicerGUI:
    """
    Main GUI application for image splicing.

    This class creates and manages the tkinter interface for image splicing,
    including file selection, parameter controls, preview display, and save functionality.

    :param root: The root tkinter window
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Image Splicer - Enhanced")
        self.root.geometry("1200x900")

        # Variables for file paths
        self.image1_path = tk.StringVar()
        self.image2_path = tk.StringVar()

        # Variables for parameters
        self.segments_var = tk.IntVar(value=4)
        self.crop_var = tk.StringVar(value="right")
        self.switch_var = tk.BooleanVar(value=False)
        self.slice_width1_var = tk.IntVar(value=0)  # 0 means auto
        self.slice_width2_var = tk.IntVar(value=0)  # 0 means auto
        self.use_custom_width1 = tk.BooleanVar(value=False)
        self.use_custom_width2 = tk.BooleanVar(value=False)

        # Preview variables
        self.preview_image = None
        self.preview_photo = None

        # Image info variables
        self.image1_info = {}
        self.image2_info = {}

        # Splice info variable
        self.current_splice_info = {}

        self.setup_ui()

        # Bind events for auto-preview
        self.image1_path.trace("w", self.on_parameter_change)
        self.image2_path.trace("w", self.on_parameter_change)
        self.segments_var.trace("w", self.on_parameter_change)
        self.crop_var.trace("w", self.on_parameter_change)
        self.switch_var.trace("w", self.on_parameter_change)
        self.slice_width1_var.trace("w", self.on_parameter_change)
        self.slice_width2_var.trace("w", self.on_parameter_change)
        self.use_custom_width1.trace("w", self.on_parameter_change)
        self.use_custom_width2.trace("w", self.on_parameter_change)

    def setup_ui(self):
        """
        Set up the user interface.

        Creates and arranges all GUI components including file selection,
        parameter controls, preview area, and action buttons.
        """
        # Create main notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Main tab
        main_frame = ttk.Frame(notebook)
        notebook.add(main_frame, text="Splice Images")

        # Info tab
        info_frame = ttk.Frame(notebook)
        notebook.add(info_frame, text="Image Information")

        # Splice info tab
        splice_info_frame = ttk.Frame(notebook)
        notebook.add(splice_info_frame, text="Splice Information")

        self.setup_main_tab(main_frame)
        self.setup_info_tab(info_frame)
        self.setup_splice_info_tab(splice_info_frame)

    def setup_main_tab(self, parent):
        """
        Set up the main splicing tab.

        :param parent: Parent widget for the main tab
        """
        # Create main container with paned window for better layout
        main_paned = ttk.PanedWindow(parent, orient="horizontal")
        main_paned.pack(fill="both", expand=True)

        # Left panel for controls and thumbnails
        left_panel = ttk.Frame(main_paned)
        main_paned.add(left_panel, weight=1)

        # Right panel for preview
        right_panel = ttk.Frame(main_paned)
        main_paned.add(right_panel, weight=2)

        # File selection and thumbnails frame
        file_frame = ttk.LabelFrame(left_panel, text="Image Selection", padding="10")
        file_frame.pack(fill="x", pady=(0, 10))

        # Create thumbnail frames
        thumbnails_frame = ttk.Frame(file_frame)
        thumbnails_frame.pack(fill="x", pady=(0, 10))

        self.thumbnail1 = ImageThumbnailFrame(thumbnails_frame, "First Image")
        self.thumbnail1.pack(side="left", padx=(0, 10), fill="both", expand=True)

        self.thumbnail2 = ImageThumbnailFrame(thumbnails_frame, "Second Image")
        self.thumbnail2.pack(side="left", padx=(10, 0), fill="both", expand=True)

        # File selection controls
        controls_frame = ttk.Frame(file_frame)
        controls_frame.pack(fill="x")

        # First image
        ttk.Label(controls_frame, text="First Image:").grid(
            row=0, column=0, sticky="w", pady=2
        )
        ttk.Entry(controls_frame, textvariable=self.image1_path, width=35).grid(
            row=0, column=1, padx=(10, 5), pady=2, sticky="ew"
        )
        ttk.Button(controls_frame, text="Browse", command=self.browse_image1).grid(
            row=0, column=2, padx=(5, 0), pady=2
        )

        # Second image
        ttk.Label(controls_frame, text="Second Image:").grid(
            row=1, column=0, sticky="w", pady=2
        )
        ttk.Entry(controls_frame, textvariable=self.image2_path, width=35).grid(
            row=1, column=1, padx=(10, 5), pady=2, sticky="ew"
        )
        ttk.Button(controls_frame, text="Browse", command=self.browse_image2).grid(
            row=1, column=2, padx=(5, 0), pady=2
        )

        controls_frame.columnconfigure(1, weight=1)

        # Parameters frame
        params_frame = ttk.LabelFrame(
            left_panel, text="Splicing Parameters", padding="10"
        )
        params_frame.pack(fill="x", pady=(0, 10))

        # Segments
        ttk.Label(params_frame, text="Number of Segments:").grid(
            row=0, column=0, sticky="w", pady=2
        )
        segments_spinbox = ttk.Spinbox(
            params_frame, from_=1, to=50, textvariable=self.segments_var, width=10
        )
        segments_spinbox.grid(row=0, column=1, padx=(10, 0), pady=2, sticky="w")

        # Crop direction
        ttk.Label(params_frame, text="Crop Direction:").grid(
            row=1, column=0, sticky="w", pady=2
        )
        crop_frame = ttk.Frame(params_frame)
        crop_frame.grid(row=1, column=1, padx=(10, 0), pady=2, sticky="w")

        ttk.Radiobutton(
            crop_frame, text="Left", variable=self.crop_var, value="left"
        ).pack(side="left")
        ttk.Radiobutton(
            crop_frame, text="Right", variable=self.crop_var, value="right"
        ).pack(side="left", padx=(10, 0))
        ttk.Radiobutton(
            crop_frame, text="None", variable=self.crop_var, value="none"
        ).pack(side="left", padx=(10, 0))

        # Switch
        ttk.Checkbutton(
            params_frame, text="Start with second image", variable=self.switch_var
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=2)

        # Custom slice widths
        ttk.Label(
            params_frame, text="Custom Slice Widths:", font=("TkDefaultFont", 9, "bold")
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 2))

        # First image slice width
        slice1_frame = ttk.Frame(params_frame)
        slice1_frame.grid(row=4, column=0, columnspan=2, sticky="w", pady=2)

        ttk.Checkbutton(
            slice1_frame,
            text="Custom width for first image:",
            variable=self.use_custom_width1,
        ).pack(side="left")

        self.slice1_spinbox = ttk.Spinbox(
            slice1_frame,
            from_=1,
            to=1000,
            textvariable=self.slice_width1_var,
            width=10,
            state="disabled",
        )
        self.slice1_spinbox.pack(side="left", padx=(10, 0))
        ttk.Label(slice1_frame, text="pixels").pack(side="left", padx=(5, 0))

        # Second image slice width
        slice2_frame = ttk.Frame(params_frame)
        slice2_frame.grid(row=5, column=0, columnspan=2, sticky="w", pady=2)

        ttk.Checkbutton(
            slice2_frame,
            text="Custom width for second image:",
            variable=self.use_custom_width2,
        ).pack(side="left")

        self.slice2_spinbox = ttk.Spinbox(
            slice2_frame,
            from_=1,
            to=1000,
            textvariable=self.slice_width2_var,
            width=10,
            state="disabled",
        )
        self.slice2_spinbox.pack(side="left", padx=(10, 0))
        ttk.Label(slice2_frame, text="pixels").pack(side="left", padx=(5, 0))

        # Bind custom width checkboxes
        self.use_custom_width1.trace("w", self.toggle_custom_width1)
        self.use_custom_width2.trace("w", self.toggle_custom_width2)

        # Action buttons
        button_frame = ttk.Frame(left_panel)
        button_frame.pack(fill="x", pady=(0, 10))

        ttk.Button(
            button_frame, text="Update Preview", command=self.update_preview
        ).pack(side="left", padx=(0, 10))
        ttk.Button(button_frame, text="Save Image", command=self.save_image).pack(
            side="left"
        )

        # Preview frame (right panel)
        preview_frame = ttk.LabelFrame(right_panel, text="Preview", padding="10")
        preview_frame.pack(fill="both", expand=True)

        # Canvas for preview with scrollbars
        canvas_frame = ttk.Frame(preview_frame)
        canvas_frame.pack(fill="both", expand=True)

        self.preview_canvas = tk.Canvas(canvas_frame, bg="white")
        v_scrollbar = ttk.Scrollbar(
            canvas_frame, orient="vertical", command=self.preview_canvas.yview
        )
        h_scrollbar = ttk.Scrollbar(
            canvas_frame, orient="horizontal", command=self.preview_canvas.xview
        )

        self.preview_canvas.configure(
            yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set
        )

        self.preview_canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

    def setup_info_tab(self, parent):
        """
        Set up the image information tab.

        :param parent: Parent widget for the info tab
        """
        # Create frames for each image
        image1_info_frame = ttk.LabelFrame(
            parent, text="First Image Information", padding="10"
        )
        image1_info_frame.pack(fill="x", pady=(0, 10))

        image2_info_frame = ttk.LabelFrame(
            parent, text="Second Image Information", padding="10"
        )
        image2_info_frame.pack(fill="x")

        # Create text widgets for displaying info
        self.image1_info_text = tk.Text(
            image1_info_frame, height=8, width=60, state="disabled"
        )
        self.image1_info_text.pack(fill="both", expand=True)

        self.image2_info_text = tk.Text(
            image2_info_frame, height=8, width=60, state="disabled"
        )
        self.image2_info_text.pack(fill="both", expand=True)

    def setup_splice_info_tab(self, parent):
        """
        Set up the splice information tab.

        :param parent: Parent widget for the splice info tab
        """
        # Create scrollable text widget for splice information
        info_frame = ttk.LabelFrame(
            parent, text="Splice Calculation Details", padding="10"
        )
        info_frame.pack(fill="both", expand=True)

        # Text widget with scrollbar
        text_frame = ttk.Frame(info_frame)
        text_frame.pack(fill="both", expand=True)

        self.splice_info_text = tk.Text(
            text_frame, wrap="word", state="disabled", font=("Courier", 10)
        )
        scrollbar = ttk.Scrollbar(
            text_frame, orient="vertical", command=self.splice_info_text.yview
        )

        self.splice_info_text.configure(yscrollcommand=scrollbar.set)

        self.splice_info_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def toggle_custom_width1(self, *args):
        """Toggle the state of the first image custom width spinbox."""
        if self.use_custom_width1.get():
            self.slice1_spinbox.config(state="normal")
        else:
            self.slice1_spinbox.config(state="disabled")

    def toggle_custom_width2(self, *args):
        """Toggle the state of the second image custom width spinbox."""
        if self.use_custom_width2.get():
            self.slice2_spinbox.config(state="normal")
        else:
            self.slice2_spinbox.config(state="disabled")

    def browse_image1(self):
        """
        Browse for the first image.

        Opens a file dialog to select the first input image and updates
        the corresponding path variable.
        """
        filename = filedialog.askopenfilename(
            title="Select First Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"),
                ("All files", "*.*"),
            ],
        )
        if filename:
            self.image1_path.set(filename)
            self.update_image_info(filename, 1)

    def browse_image2(self):
        """
        Browse for the second image.

        Opens a file dialog to select the second input image and updates
        the corresponding path variable.
        """
        filename = filedialog.askopenfilename(
            title="Select Second Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"),
                ("All files", "*.*"),
            ],
        )
        if filename:
            self.image2_path.set(filename)
            self.update_image_info(filename, 2)

    def update_image_info(self, image_path, image_num):
        """
        Update image information display.

        :param image_path: Path to the image file
        :param image_num: Image number (1 or 2)
        """
        try:
            info = get_image_info(image_path)

            if image_num == 1:
                self.image1_info = info
                text_widget = self.image1_info_text
                self.thumbnail1.update_image(image_path, info)
            else:
                self.image2_info = info
                text_widget = self.image2_info_text
                self.thumbnail2.update_image(image_path, info)

            # Update the text widget
            text_widget.config(state="normal")
            text_widget.delete(1.0, tk.END)

            info_text = f"""Filename: {info["filename"]}
Dimensions: {info["dimensions"]}
Width: {info["width"]} pixels
Height: {info["height"]} pixels
Color Mode: {info["mode"]}
Format: {info["format"]}
File Size: {info["file_size"]}
"""
            text_widget.insert(1.0, info_text)
            text_widget.config(state="disabled")

            # Update slice width limits
            if image_num == 1:
                self.slice1_spinbox.config(to=info["width"])
                if self.slice_width1_var.get() == 0:
                    self.slice_width1_var.set(info["width"] // 4)
            else:
                self.slice2_spinbox.config(to=info["width"])
                if self.slice_width2_var.get() == 0:
                    self.slice_width2_var.set(info["width"] // 4)

        except Exception as e:
            messagebox.showerror("Error", f"Could not read image information: {e}")
            if image_num == 1:
                self.thumbnail1.clear()
            else:
                self.thumbnail2.clear()

    def update_splice_info(self):
        """Update the splice information display."""
        if not self.image1_path.get() or not self.image2_path.get():
            self.current_splice_info = {}
            self.splice_info_text.config(state="normal")
            self.splice_info_text.delete(1.0, tk.END)
            self.splice_info_text.insert(
                1.0, "Please select both images to see splice information."
            )
            self.splice_info_text.config(state="disabled")
            return

        try:
            # Get parameters
            crop_type = CropType(self.crop_var.get())
            slice_width1 = (
                self.slice_width1_var.get() if self.use_custom_width1.get() else None
            )
            slice_width2 = (
                self.slice_width2_var.get() if self.use_custom_width2.get() else None
            )

            # Calculate splice info
            self.current_splice_info = calculate_splice_info(
                self.image1_path.get(),
                self.image2_path.get(),
                self.segments_var.get(),
                crop=crop_type,
                slice_width1=slice_width1,
                slice_width2=slice_width2,
            )

            # Format and display the information
            formatted_info = format_splice_info(self.current_splice_info)

            self.splice_info_text.config(state="normal")
            self.splice_info_text.delete(1.0, tk.END)
            self.splice_info_text.insert(1.0, formatted_info)
            self.splice_info_text.config(state="disabled")

        except Exception as e:
            self.splice_info_text.config(state="normal")
            self.splice_info_text.delete(1.0, tk.END)
            self.splice_info_text.insert(
                1.0, f"Error calculating splice information: {e}"
            )
            self.splice_info_text.config(state="disabled")

    def on_parameter_change(self, *args):
        """
        Called when any parameter changes to auto-update preview.

        :param args: Variable trace arguments (unused)
        """
        # Update splice info
        self.root.after_idle(self.update_splice_info)

        # Only update preview if both images are selected
        if self.image1_path.get() and self.image2_path.get():
            self.root.after_idle(self.update_preview)

    def update_preview(self):
        """
        Update the preview image.

        Generates a new spliced image using current parameters and displays
        it in the preview canvas. The image is scaled down if necessary to
        fit within the preview area.

        :raises messagebox.showwarning: If both images are not selected
        :raises messagebox.showerror: If splicing fails
        """
        if not self.image1_path.get() or not self.image2_path.get():
            messagebox.showwarning("Warning", "Please select both images first.")
            return

        try:
            # Get parameters
            crop_type = CropType(self.crop_var.get())

            # Get slice widths
            slice_width1 = (
                self.slice_width1_var.get() if self.use_custom_width1.get() else None
            )
            slice_width2 = (
                self.slice_width2_var.get() if self.use_custom_width2.get() else None
            )

            # Perform splicing
            self.preview_image = splice(
                self.image1_path.get(),
                self.image2_path.get(),
                self.segments_var.get(),
                crop=crop_type,
                switch=self.switch_var.get(),
                slice_width1=slice_width1,
                slice_width2=slice_width2,
            )

            # Scale image for preview if too large
            preview_img = self.preview_image.copy()
            max_width, max_height = 800, 600

            if preview_img.width > max_width or preview_img.height > max_height:
                # Calculate scaling factor
                scale_x = max_width / preview_img.width
                scale_y = max_height / preview_img.height
                scale = min(scale_x, scale_y)

                new_width = int(preview_img.width * scale)
                new_height = int(preview_img.height * scale)
                preview_img = preview_img.resize(
                    (new_width, new_height), Image.Resampling.LANCZOS
                )

            # Convert to PhotoImage and display
            self.preview_photo = ImageTk.PhotoImage(preview_img)

            # Clear canvas and add image
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(
                0, 0, anchor="nw", image=self.preview_photo
            )

            # Update scroll region
            self.preview_canvas.configure(scrollregion=self.preview_canvas.bbox("all"))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to create preview: {e}")

    def save_image(self):
        """
        Save the spliced image.

        Opens a file dialog to select the output location and saves the
        current preview image with appropriate format options.

        :raises messagebox.showwarning: If no preview image exists
        :raises messagebox.showerror: If saving fails
        """
        if not self.preview_image:
            messagebox.showwarning(
                "Warning", "No image to save. Please create a preview first."
            )
            return

        filename = filedialog.asksaveasfilename(
            title="Save Spliced Image",
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("All files", "*.*"),
            ],
        )

        if filename:
            try:
                # Save with appropriate options
                save_kwargs = {}
                if filename.lower().endswith((".jpg", ".jpeg")):
                    save_kwargs["quality"] = 95
                    save_kwargs["optimize"] = True

                self.preview_image.save(filename, **save_kwargs)
                messagebox.showinfo(
                    "Success", f"Image saved successfully to:\n{filename}"
                )

            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {e}")


def main():
    """
    Run the enhanced GUI application.

    Creates the main tkinter window and starts the GUI event loop.
    """
    root = tk.Tk()
    SplicerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
