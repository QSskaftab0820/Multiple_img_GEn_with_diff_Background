# # # import os
# # # import random
# # # import streamlit as st
# # # from PIL import Image
# # # from rembg import remove

# # # # -------------------
# # # # Streamlit UI
# # # # -------------------
# # # st.set_page_config(page_title="Background Changer", page_icon="🎨", layout="wide")
# # # st.title("🖼️ AI Background Changer")
# # # st.write("Upload one main image (subject) and multiple background images to generate high-quality results.")

# # # # Upload main subject
# # # subject_file = st.file_uploader("Upload your main subject image", type=["jpg", "jpeg", "png"])

# # # # Upload background images
# # # background_files = st.file_uploader("Upload background images", type=["jpg", "jpeg", "png"], accept_multiple_files=True)

# # # # Number of images to generate
# # # num_images = st.number_input("Number of images to generate", min_value=1, max_value=1000, value=10)

# # # # Output folder
# # # output_path = "generated_images"
# # # os.makedirs(output_path, exist_ok=True)

# # # # -------------------
# # # # Function to scale subject proportionally
# # # # -------------------
# # # def create_random_image(subject, background_img, index):
# # #     background = background_img.convert("RGBA")
# # #     bg_width, bg_height = background.size

# # #     # Scale subject to 40–60% of background height
# # #     target_height = int(bg_height * random.uniform(0.4, 0.6))
# # #     scale_ratio = target_height / subject.height
# # #     target_width = int(subject.width * scale_ratio)
# # #     subject_resized = subject.resize((target_width, target_height), Image.LANCZOS)

# # #     # Center subject at bottom
# # #     pos_x = (bg_width - target_width) // 2
# # #     pos_y = bg_height - target_height

# # #     composite = background.copy()
# # #     composite.paste(subject_resized, (pos_x, pos_y), subject_resized)

# # #     save_path = os.path.join(output_path, f"gen_{index}.jpg")
# # #     composite.convert("RGB").save(save_path, quality=95)
# # #     return save_path

# # # # -------------------
# # # # Process on Button Click
# # # # -------------------
# # # if st.button("Generate Images"):
# # #     if not subject_file or not background_files:
# # #         st.error("Please upload both a subject image and at least one background image.")
# # #     else:
# # #         # Remove background from subject
# # #         st.info("Removing background from subject image...")
# # #         subject_img = Image.open(subject_file).convert("RGBA")
# # #         subject_img = remove(subject_img)

# # #         st.info(f"Generating {num_images} images...")
# # #         generated_files = []

# # #         for i in range(num_images):
# # #             bg_file = random.choice(background_files)
# # #             background_img = Image.open(bg_file)
# # #             out_path = create_random_image(subject_img, background_img, i + 1)
# # #             generated_files.append(out_path)

# # #         st.success("✅ Done! Here are your generated images:")

# # #         # Display results
# # #         cols = st.columns(3)
# # #         for idx, img_path in enumerate(generated_files):
# # #             with cols[idx % 3]:
# # #                 st.image(img_path, use_container_width=True)

# # import streamlit as st
# # from PIL import Image
# # import os
# # import zipfile
# # import io
# # import random

# # # Streamlit UI
# # st.title("Image Background Changer")
# # st.write("Upload an image and replace its background with random backgrounds.")

# # # Input image upload
# # input_image = st.file_uploader("Upload the main image", type=["png", "jpg", "jpeg"])
# # background_images = st.file_uploader(
# #     "Upload background images", type=["png", "jpg", "jpeg"], accept_multiple_files=True
# # )

# # # Output directory in memory
# # generated_images = []

# # if input_image and background_images:
# #     # Open main image
# #     main_img = Image.open(input_image).convert("RGBA")

# #     for bg_img_file in background_images:
# #         bg_img = Image.open(bg_img_file).convert("RGBA")

# #         # Resize main image to match background height while keeping aspect ratio
# #         scale_factor = bg_img.height / main_img.height
# #         new_width = int(main_img.width * scale_factor)
# #         resized_main = main_img.resize((new_width, bg_img.height), Image.LANCZOS)

# #         # Center the main image on the background
# #         position = ((bg_img.width - resized_main.width) // 2, 0)
# #         combined = bg_img.copy()
# #         combined.paste(resized_main, position, resized_main)

# #         generated_images.append(combined)

# #     # Display results
# #     st.subheader("Generated Images")
# #     for img in generated_images:
# #         st.image(img, use_container_width=True)

# #     # Download as ZIP
# #     zip_buffer = io.BytesIO()
# #     with zipfile.ZipFile(zip_buffer, "w") as zip_file:
# #         for i, img in enumerate(generated_images):
# #             img_bytes = io.BytesIO()
# #             img.save(img_bytes, format="PNG")
# #             zip_file.writestr(f"generated_{i+1}.png", img_bytes.getvalue())
# #     zip_buffer.seek(0)

# #     st.download_button(
# #         label="Download All as ZIP",
# #         data=zip_buffer,
# #         file_name="generated_images.zip",
# #         mime="application/zip"
# #     )

import streamlit as st
from PIL import Image
from rembg import remove
import os
import zipfile
import io

st.title("Background Replacement Web App")
st.write("Upload a subject image, remove its background, and place it on multiple backgrounds.")

# Uploads
input_image = st.file_uploader("Upload Subject Image", type=["png", "jpg", "jpeg"])
background_images = st.file_uploader(
    "Upload Background Images", type=["png", "jpg", "jpeg"], accept_multiple_files=True
)

output_format = st.selectbox("Select Output Format", ["PNG", "JPG"])
generate_button = st.button("Generate Images")

generated_images = []

if generate_button and input_image and background_images:
    # Step 1: Remove background from subject
    subject_img = Image.open(input_image).convert("RGBA")
    subject_no_bg = remove(subject_img)  # background removed

    for bg_img_file in background_images:
        bg_img = Image.open(bg_img_file).convert("RGBA")

        # Step 2: Resize subject proportionally to background height
        scale_factor = bg_img.height / subject_no_bg.height
        new_width = int(subject_no_bg.width * scale_factor)
        resized_subject = subject_no_bg.resize((new_width, bg_img.height), Image.LANCZOS)

        # Step 3: Center subject on background
        position = ((bg_img.width - resized_subject.width) // 2, 0)
        combined = bg_img.copy()
        combined.paste(resized_subject, position, resized_subject)

        # Step 4: Save in chosen format
        if output_format == "JPG":
            combined = combined.convert("RGB")  # JPG doesn't support transparency
        generated_images.append(combined)

    # Step 5: Display generated images
    st.subheader("Generated Images")
    for img in generated_images:
        st.image(img, use_container_width=True)

    # Step 6: Create ZIP for download
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w") as zip_file:
        for i, img in enumerate(generated_images):
            img_bytes = io.BytesIO()
            img.save(img_bytes, format=output_format)
            zip_file.writestr(f"generated_{i+1}.{output_format.lower()}", img_bytes.getvalue())
    zip_buffer.seek(0)

    st.download_button(
        label=f"Download All Images as ZIP ({output_format})",
        data=zip_buffer,
        file_name=f"generated_images_{output_format.lower()}.zip",
        mime="application/zip"
    )

elif generate_button:
    st.warning("Please upload both a subject image and at least one background image.")


