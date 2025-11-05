# MudhoLegumeProject

<p><center>This Crushed my laptop the first time i ran it</center></p>
#### Kotlin App + Train + DjangoBackend

```bash
ionic serve
ionic capacitor run
ionic capacitor run android
ionic capacitor build android
ionic capacitor run android -l --external
ionic capacitor run ios --livereload --external
ionic capacitor run ios --livereload-url=http://localhost:8100
ionic build --release --prod
vite build
```

---

### 1. **Project Setup and Data Retrieval**

- The dataset being used is 'beans', loaded using `tensorflow_datasets` (TFDS).
- The `retrive_data()` function loads the test dataset (`test_ds`) and provides information about the dataset (`info`), including labels and shapes.
- `get_training_data()` retrieves the training and validation datasets.
- All datasets are returned in supervised form, i.e., `(image, label)` tuples.

---

### 2. **Data Preprocessing (Wrangling)**

- The function `wrangle_data_GenPlus()` processes the datasets:
  - **Training set**: Images are normalized by scaling pixel values to [0, 1]. Data augmentation techniques such as horizontal flipping, zoom, and rotation are applied using `ImageDataGenerator`.
  - **Validation and test sets**: The data is batched and prefetched for faster loading during training.
- The function supports batching for different dataset splits (train, valid, test).

---

### 3. **Model Architecture (Full CNN)**

- The CNN is created using `tf.keras.Sequential` and consists of:
  - **Input Layer**: Accepts images with shape `(500, 500, 3)` (500x500 RGB images).
  - **Resizing Layer**: Images are resized to `(125, 125)` to reduce computational cost.
  - **Convolutional Layers**:
    - Three sets of Conv2D and MaxPooling layers are used for feature extraction.
    - The first two Conv2D layers use 64 filters, while the next three use 128 filters.
  - **Flatten Layer**: Converts the 2D feature maps to a 1D vector.
  - **Fully Connected (Dense) Layers**:
    - 256 units followed by 128 units, both with ReLU activation.
    - The final output layer has 3 units (for the 3 classes in the beans dataset) with softmax activation for classification.
- `compileModel()` compiles the model using:
  - **Adam optimizer**
  - **Sparse Categorical Crossentropy (loss)**: Used for multi-class classification.
  - **Accuracy metric**

---

### 4. **Training**

- The model is trained using `model.fit()` for 70 epochs.
- `train_data` and `valid_data` are passed as input to train the model and validate on unseen data.

---

### 5. **History Visualization**

- `plot_History()` function visualizes the training and validation loss/accuracy over epochs using Matplotlib. The plot displays the model's performance with grid lines and limits set between 0 and 1 on the y-axis.

---

### 6. **Evaluation and Saving**

- The model's performance is evaluated on the test dataset using `model.evaluate(test_data)`.
- The trained model is saved in both Keras (`.keras`) and TensorFlow Lite (`.tflite`) formats:
  - **Keras Model**: Saved as `"legumebeans.keras"`.
  - **TensorFlow Lite Model**:
    - Converted using `TFLiteConverter` and saved as `"legumebeans.tflite"`. This format is useful for deploying models on mobile or edge devices.

---

### 7. **Additional Information**

- The script uses Google Colab's file system (`drive.mount`) to mount Google Drive for accessing/saving files.
- The batch size used during training, validation, and testing is set to 64.

---

These notes cover the key functions, model architecture, and the training process involved in the script.
