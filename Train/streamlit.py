import streamlit as st
from PIL import Image
import numpy as np
import tensorflow as tf

LABELS = ["Angular Leaf Spot", "Bean Rust", "Healthy"]


@st.cache_resource
def get_model():
    return tf.keras.models.load_model("legumebeans.h5", compile=False)


def predict(img):
    # Must match training: RGB, 500x500, pixels scaled to [0, 1].
    array = np.asarray(img.convert("RGB").resize((500, 500)), dtype=np.float32) / 255.0
    probs = get_model().predict(array[None, ...], verbose=0)[0]
    best = int(np.argmax(probs))
    return LABELS[best], float(probs[best])


def main():
    st.title('Image Upload and Display App')

    # Create a file uploader widget to allow users to upload images
    uploaded_file = st.file_uploader("Choose an image...", type=['jpg', 'jpeg', 'png'])

    if uploaded_file is not None:
        # Use PIL to open image formats like .jpg, .png, etc.
        image = Image.open(uploaded_file)
        label, confidence = predict(image)
        st.title(f"{label} ({confidence:.0%})")

        # Display the image
        st.image(image, caption='Uploaded Image.', use_column_width=True)

if __name__ == "__main__":
    main()
