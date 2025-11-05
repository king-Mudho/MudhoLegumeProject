import tensorflow as tf
import tensorflow_datasets as tfds
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

projectName = 'beans'

def retrieve_data():
    test_ds, info = tfds.load(projectName, split='test', as_supervised=True, with_info=True, shuffle_files=True)
    print(info)
    print(f'Classes: {info.features["label"].names}')
    print(test_ds.element_spec)
    return test_ds, info

def get_training_data():
    validation_data = tfds.load(projectName, split='validation', as_supervised=True)
    training_data = tfds.load(projectName, split='train', as_supervised=True)
    return training_data, validation_data

def preprocess_data(dataset, split, batch_size=32):
    wrangled = dataset.map(lambda img, lbl: (tf.image.resize(img, (224, 224))/255.0, lbl))
    if split == 'train':
        wrangled = wrangled.map(lambda img, lbl: (tf.image.random_flip_left_right(img), lbl))
        wrangled = wrangled.shuffle(buffer_size=1000)
    wrangled = wrangled.batch(batch_size)
    wrangled = wrangled.prefetch(tf.data.AUTOTUNE)
    return wrangled

def compile_model(model):
    model.compile(optimizer=tf.keras.optimizers.Adam(),
                  loss=tf.keras.losses.sparse_categorical_crossentropy,
                  metrics=['accuracy'])
    print(model.summary())
    return model

def create_mobilenetv2_model():
    base_model = tf.keras.applications.MobileNetV2(input_shape=(224, 224, 3),
                                                    include_top=False,
                                                    weights='imagenet')
    base_model.trainable = False
    global_average_layer = tf.keras.layers.GlobalAveragePooling2D()
    prediction_layer = tf.keras.layers.Dense(3, activation='softmax')
    model = tf.keras.Sequential([
        base_model,
        global_average_layer,
        prediction_layer
    ])
    return compile_model(model)

# prepare the data
test_ds, info = retrieve_data()
train_ds, valid_ds = get_training_data()

batch_size = 64
train_data = preprocess_data(train_ds, 'train', batch_size=batch_size)
valid_data = preprocess_data(valid_ds, 'valid', batch_size=batch_size)
test_data = preprocess_data(test_ds, 'test', batch_size=batch_size)

# create MobileNetV2 model
model = create_mobilenetv2_model()

# fit the model
history = model.fit(train_data, validation_data=valid_data, epochs=70)

def plot_history(history):
    pd.DataFrame(history.history).plot(figsize=(8, 5))
    plt.grid(True)
    plt.gca().set_ylim(0, 1)
    plt.show()

plot_history(history)

print(model.evaluate(test_data))

model.save("legumebeans_mobilenetv2.keras")

# Convert the model to TensorFlow Lite
converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

# Save the model
with open('legumebeans_mobilenetv2.tflite', 'wb') as f:
    f.write(tflite_model)
