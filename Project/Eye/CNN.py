import cv2
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.optimizers import Adam

# Define model architecture
def build_model(input_shape):
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
        MaxPooling2D((2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D((2, 2)),
        Conv2D(128, (3, 3), activation='relu'),
        Flatten(),
        Dense(128, activation='relu'),
        Dropout(0.5),
        Dense(5, activation='softmax')  # Assuming 5 classes for gaze directions
    ])
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    return model

# Function to load and preprocess the dataset
def load_data(directory):
    datagen = ImageDataGenerator(rescale=1./255, validation_split=0.2)  # Rescale the images and split the data
    train_generator = datagen.flow_from_directory(
        directory,
        target_size=(26, 34),
        batch_size=32,
        class_mode='sparse',  # labels are provided as integers
        subset='training'
    )
    validation_generator = datagen.flow_from_directory(
        directory,
        target_size=(26, 34),
        batch_size=32,
        class_mode='sparse',
        subset='validation'
    )
    return train_generator, validation_generator

# Main execution flow
if __name__ == "__main__":
    input_shape = (26, 34, 1)  # Input shape of the images; grayscale images
    model = build_model(input_shape)  # Build the CNN model

    # Change 'E:\Path\To\Dataset' to the path where your datasets are stored
    train_gen, val_gen = load_data('E:\Pycharm\myenv\Thesis\Eye\Model\keras_model.h5')  # Load data

    # Train the model
    history = model.fit(
        train_gen,
        steps_per_epoch=train_gen.samples // train_gen.batch_size,
        epochs=10,  # Number of epochs to train
        validation_data=val_gen,
        validation_steps=val_gen.samples // val_gen.batch_size
    )

    # Save the model
    model.save('gaze_classification_model.h5')

    # Evaluate the model on the validation set
    print("Evaluating model...")
    val_loss, val_acc = model.evaluate(val_gen)
    print(f"Validation Accuracy: {val_acc*100:.2f}%")

    # Load the trained model (optional, demonstrates loading)
    model = load_model('gaze_classification_model.h5')

    # Predict function to use with new data
    def predict_gaze(image_path):
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        img = cv2.resize(img, (34, 26))  # Resize to the input size expected by the model
        img = img / 255.0  # Normalize pixel values
        img = np.expand_dims(img, axis=-1)  # Add channel dimension
        img = np.expand_dims(img, axis=0)  # Add batch dimension
        prediction = model.predict(img)
        return np.argmax(prediction)  # Return the predicted class index

    # Example usage; replace 'path/to/test/image.jpg' with your test image path
    direction_index = predict_gaze('E:\Pycharm\myenv\Thesis\Eye\Model/image.jpg')
    print(f"Predicted gaze direction index: {direction_index}")
