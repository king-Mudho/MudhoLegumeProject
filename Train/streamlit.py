import streamlit as st
from PIL import Image
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import  load_model


def pedict(img):
    # Load the model
    model = load_model("legumebeans.h5")
    img_array = tf.keras.utils.img_to_array(img)
    img_array = tf.expand_dims(img_array, 0) # Create a batch

    predictions = model.predict(img_array)
    score = tf.nn.softmax(predictions[0]) #[Angular , been rust , healthy]
    return list(predictions[0]) ,float(score[0])


def main():
    st.title('Image Upload and Display App')

    # Create a file uploader widget to allow users to upload images
    uploaded_file = st.file_uploader("Choose an image...", type=['jpg', 'jpeg', 'png'])

    if uploaded_file is not None:
        # Use PIL to open image formats like .jpg, .png, etc.
        image = Image.open(uploaded_file).resize((500, 500))
        st.title(pedict(image))

        # Display the image
        st.image(image, caption='Uploaded Image.', use_column_width=True)

if __name__ == "__main__":
    main()
