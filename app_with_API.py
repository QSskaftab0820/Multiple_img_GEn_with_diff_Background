import streamlit as st
from rembg import remove
from PIL import Image
import requests
import io
import zipfile
import os

# ---------------------
# CONFIG
# ---------------------
UNSPLASH_ACCESS_KEY = "MHWi_98mrcploI79LkX9iWxTyFCMUUqTe7gy7W5v49A"  # Replace with your key
OUTPUT_DIR = "generated_images"

# ---------------------
# Helper: Fetch Backgrounds
# # ---------------------
# def fetch_backgrounds(query, count=5):
#     url = f"https://api.unsplash.com/search/photos?query={query}&per_page={count}&orientation=landscape&client_id={UNSPLASH_ACCESS_KEY}"
#     response = requests.get(url).json()
#     images = []
#     for result in response["results"]:
#         img_url = result["urls"]["full"]  # full resolution
#         img_data = requests.get(img_url).content
#         img = Image.open(io.BytesIO(img_data)).convert("RGB")
#         images.append(img)
#     return images

def fetch_backgrounds(query, count=5):
    images = []
    per_page = 30
    pages_needed = (count // per_page) + 1

    for page in range(1, pages_needed + 1):
        remaining = count - len(images)
        fetch_count = min(per_page, remaining)

        url = f"https://api.unsplash.com/search/photos?query={query}&per_page={fetch_count}&page={page}&orientation=landscape&client_id={UNSPLASH_ACCESS_KEY}"
        response = requests.get(url).json()

        for result in response.get("results", []):
            img_url = result["urls"]["full"]
            img_data = requests.get(img_url).content
            img = Image.open(io.BytesIO(img_data)).convert("RGB")
            images.append(img)

        if len(images) >= count:
            break

    return images


# ---------------------
# Helper: Overlay Subject on Background
# ---------------------
def overlay_subject(background, subject):
    bg = background.resize(subject.size)
    bg.paste(subject, (0, 0), subject)
    return bg

# ---------------------
# Helper: Save as ZIP
# ---------------------
def save_images_as_zip(images):
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w") as zf:
        for idx, img in enumerate(images):
            img_bytes = io.BytesIO()
            img.save(img_bytes, format="PNG")
            zf.writestr(f"generated_{idx+1}.png", img_bytes.getvalue())
    zip_buffer.seek(0)
    return zip_buffer

# ---------------------
# Streamlit UI
# ---------------------
st.title("🖼️ AI Background Changer with Unsplash")
st.write("Upload your photo, enter a keyword, and generate multiple images with high-quality Unsplash backgrounds.")

uploaded_file = st.file_uploader("Upload your photo", type=["png", "jpg", "jpeg"])
keyword = st.text_input("Enter background keyword (e.g., 'beach', 'mountains')", "nature")
num_images = st.slider("Number of backgrounds", 1, 10, 5)

if uploaded_file and keyword:
    input_image = Image.open(uploaded_file).convert("RGBA")
    st.image(input_image, caption="Original Image", use_container_width=True)

    if st.button("Generate Images"):
        st.write("🔍 Removing background...")
        subject_no_bg = remove(input_image)
        subject_no_bg = subject_no_bg.convert("RGBA")

        st.write("🌐 Fetching backgrounds from Unsplash...")
        backgrounds = fetch_backgrounds(keyword, num_images)

        st.write("🖌️ Combining subject with backgrounds...")
        generated_images = []
        for bg in backgrounds:
            final_img = overlay_subject(bg, subject_no_bg)
            generated_images.append(final_img)

        st.success(f"✅ Generated {len(generated_images)} images!")

        # Show and Download
        for i, img in enumerate(generated_images):
            st.image(img, caption=f"Image {i+1}", use_container_width=True)
            img_bytes = io.BytesIO()
            img.save(img_bytes, format="PNG")
            st.download_button(
                label=f"Download Image {i+1}",
                data=img_bytes.getvalue(),
                file_name=f"generated_{i+1}.png",
                mime="image/png"
            )

        # ZIP Download
        zip_file = save_images_as_zip(generated_images)
        st.download_button(
            label="📦 Download All as ZIP",
            data=zip_file,
            file_name="generated_images.zip",
            mime="application/zip"
        )
