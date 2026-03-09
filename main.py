

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import qrcode
import qrcode.image.svg
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer, CircleModuleDrawer, SquareModuleDrawer
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image
import os

logo_path = None

def create_qr_code(data, file_path, box_size, file_format, logo_to_add, shape, border):
    """Generates and saves a QR code with various styling options."""
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=box_size,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)

        if file_format == 'svg':
            if logo_to_add or shape != 'square':
                messagebox.showwarning("Warning", "Logo and shape styling are not supported for SVG format.")
            img = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
            img.save(file_path)
            return True

        drawer_map = {
            'square': SquareModuleDrawer(),
            'rounded': RoundedModuleDrawer(),
            'circle': CircleModuleDrawer()
        }
        
        base_img = qr.make_image(
            image_factory=StyledPilImage,
            module_drawer=drawer_map.get(shape, SquareModuleDrawer())
        ).convert('RGB')

        if logo_to_add:
            logo = Image.open(logo_to_add)
            logo_size = int(base_img.size[0] / 4)
            logo.thumbnail((logo_size, logo_size))
            pos = ((base_img.size[0] - logo.size[0]) // 2, (base_img.size[1] - logo.size[1]) // 2)
            base_img.paste(logo, pos, logo if logo.mode == 'RGBA' else None)

        if file_format == 'pdf':
            temp_png = "temp_qr_styled.png"
            base_img.save(temp_png)
            c = canvas.Canvas(file_path, pagesize=letter)
            width, height = letter
            qr_img = ImageReader(temp_png)
            c.drawImage(qr_img, 100, height - 400, width=300, height=300)
            c.save()
            os.remove(temp_png)
        else:
            base_img.save(file_path)

        return True
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
        return False

def select_logo_clicked():
    global logo_path
    path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg"), ("All files", "*.*")] )
    if path:
        logo_path = path
        logo_label.config(text=os.path.basename(path))

def generate_button_clicked():
    data = data_entry.get()
    if not data:
        messagebox.showwarning("Input Error", "Please enter data for the QR code.")
        return

    file_format = format_var.get().lower()
    box_size = quality_var.get()
    shape = shape_var.get().lower()
    border = 4 if border_var.get() else 0

    file_path = filedialog.asksaveasfilename(
        defaultextension=f".{file_format}",
        filetypes=[(f"{file_format.upper()} files", f"*.{file_format}"), ("All files", "*.*")],
        initialfile=f"qrcode.{file_format}",
        title="Save QR Code As"
    )

    if not file_path:
        return

    if create_qr_code(data, file_path, box_size, file_format, logo_path, shape, border):
        messagebox.showinfo("Success", f"QR Code saved successfully to:\n{file_path}")

def on_format_change(*args):
    if format_var.get() == 'SVG':
        shape_menu.config(state='disabled')
        logo_button.config(state='disabled')
    else:
        shape_menu.config(state='readonly')
        logo_button.config(state='normal')

# --- GUI Setup ---
app = tk.Tk()
app.title("QR Code Generator")
app.geometry("450x550")

frame = ttk.Frame(app, padding="10")
frame.pack(fill=tk.BOTH, expand=True)

data_label = ttk.Label(frame, text="Enter data or URL:")
data_label.pack(pady=5, anchor='w')
data_entry = ttk.Entry(frame)
data_entry.pack(fill='x', pady=5)
data_entry.focus()

format_label = ttk.Label(frame, text="Select file format:")
format_label.pack(pady=5, anchor='w')
format_var = tk.StringVar(value='PNG')
format_var.trace('w', on_format_change)
format_menu = ttk.Combobox(frame, textvariable=format_var, values=['PNG', 'JPEG', 'SVG', 'PDF'], state='readonly')
format_menu.pack(fill='x', pady=5)

shape_label = ttk.Label(frame, text="Select Module Shape:")
shape_label.pack(pady=5, anchor='w')
shape_var = tk.StringVar(value='Square')
shape_menu = ttk.Combobox(frame, textvariable=shape_var, values=['Square', 'Rounded', 'Circle'], state='readonly')
shape_menu.pack(fill='x', pady=5)

quality_label = ttk.Label(frame, text="Select Quality (Box Size):")
quality_label.pack(pady=5, anchor='w')

quality_frame = ttk.Frame(frame)
quality_frame.pack(fill='x', pady=5)

low_label = ttk.Label(quality_frame, text="Low")
low_label.pack(side=tk.LEFT)

high_label = ttk.Label(quality_frame, text="High")
high_label.pack(side=tk.RIGHT)

quality_var = tk.IntVar(value=10)
quality_scale = ttk.Scale(quality_frame, from_=1, to=50, orient='horizontal', variable=quality_var)
quality_scale.pack(fill='x', padx=5)

# Border option
border_var = tk.BooleanVar(value=True)
border_check = ttk.Checkbutton(frame, text="Include Border", variable=border_var)
border_check.pack(pady=10, anchor='w')

logo_button = ttk.Button(frame, text="Select Logo...", command=select_logo_clicked)
logo_button.pack(pady=10, fill='x')
logo_label = ttk.Label(frame, text="No logo selected")
logo_label.pack()

generate_button = ttk.Button(frame, text="Generate and Save QR Code", command=generate_button_clicked)
generate_button.pack(pady=20)

app.mainloop()


