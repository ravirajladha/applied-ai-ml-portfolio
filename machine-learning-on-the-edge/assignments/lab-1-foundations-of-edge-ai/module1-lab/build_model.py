"""
build_model.py
Lab 1 — Step 1: Train a compact MNIST CNN.
Represents the cloud training phase of the Edge AI lifecycle.

In the Edge AI lifecycle the model is always TRAINED on a powerful machine
(cloud / workstation) and only the finished model goes to the device. This
script is that training phase.

What I added to the brief's code (marked [added] / [changed]):
  * a fixed random seed, so my numbers in the report can be reproduced,
  * the metrics are written to results/build.json, so the notebook and the
    report read them instead of me copying numbers by hand,
  * the print messages name the file that is really saved (mnist_model.keras);
    the brief printed "mnist_model/", which is the old SavedModel folder name.
"""
import json
import os

import numpy as np
import tensorflow as tf

# [added] Same seed -> same weight initialisation and same shuffling every run,
# so accuracy / model size come out identical each time.
tf.keras.utils.set_random_seed(42)
os.makedirs('results', exist_ok=True)

# ── 1. Load and preprocess MNIST ──────────────────────────
# 60,000 training + 10,000 test images, each 28x28 grey-scale, labels 0-9.
(x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
# Conv2D expects a channel axis -> (N, 28, 28, 1). Dividing by 255 scales the
# pixels from 0..255 to 0..1, which makes gradient descent much more stable.
x_train = x_train.reshape(-1, 28, 28, 1).astype('float32') / 255.0
x_test = x_test.reshape(-1, 28, 28, 1).astype('float32') / 255.0
print(f'Training samples : {len(x_train):,}')
print(f'Test samples     : {len(x_test):,}')

# ── 2. Define model architecture ──────────────────────────
# Deliberately tiny so it fits an edge device:
#   Conv2D(8 filters, 3x3)  -> learns 8 local stroke/edge detectors      (80 params)
#   MaxPool(2x2)            -> halves height/width: 28x28 -> 14x14        (0 params)
#   Flatten                 -> 14*14*8 = 1,568 values                     (0 params)
#   Dense(32)               -> combines features            (1568*32+32 = 50,208 params)
#   Dense(10, softmax)      -> one probability per digit        (32*10+10 = 330 params)
# Total = 50,618 parameters (the brief says ~5,900; the Flatten->Dense layer
# alone is 50k, so ~50.6k is the real count — see the summary printed below).
model = tf.keras.Sequential([
    tf.keras.Input(shape=(28, 28, 1)),                  # [changed] Keras 3 style input layer
    tf.keras.layers.Conv2D(8, kernel_size=3, activation='relu', padding='same'),
    tf.keras.layers.MaxPooling2D(pool_size=2),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(10, activation='softmax'),
], name='mnist_cnn')
model.summary()   # Print parameter count

# ── 3. Compile ─────────────────────────────────────────────
# "sparse" categorical cross-entropy because the labels are plain integers
# (7, 2, 1 ...) and not one-hot vectors. Adam = adaptive learning rate optimiser.
model.compile(
    optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy'],
)

# ── 4. Train ───────────────────────────────────────────────
# 5 passes over the data, 64 images per gradient step, last 10 % of the
# training set held out as validation to watch for over-fitting.
history = model.fit(x_train, y_train, epochs=5, batch_size=64,
                    validation_split=0.1, verbose=2)

# ── 5. Evaluate ────────────────────────────────────────────
# The test set was never seen during training -> honest accuracy estimate.
loss, acc = model.evaluate(x_test, y_test, verbose=0)
print(f'\nTest accuracy : {acc:.4f}  ({acc*100:.2f}%)')

# ── 6. Save ────────────────────────────────────────────────
# .keras = one zip file with architecture + weights + optimizer state.
model.save('mnist_model.keras')
print('\n✔ Model saved to  mnist_model.keras')

# Save one test sample for consistent benchmarking later: every later step
# (edge and cloud) classifies exactly this image, so the comparison is fair.
np.save('test_sample.npy', x_test[:1])
print(f'✔ Test sample saved  (true label: {y_test[0]})')

# [added] metrics for the notebook charts and the report
with open('results/build.json', 'w') as f:
    json.dump({
        'tensorflow_version': tf.__version__,
        'params_total': int(model.count_params()),
        'epochs': 5,
        'history': {k: [float(v) for v in vals] for k, vals in history.history.items()},
        'test_loss': float(loss),
        'test_accuracy': float(acc),
        'test_sample_label': int(y_test[0]),
    }, f, indent=2)
