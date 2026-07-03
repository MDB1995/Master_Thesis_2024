import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score

# Step 1: Define Dataset Directly in Code
data = {
    'Outdoor_Temp': [-5, 0, 10, 20, 30, 40],
    'Indoor_Temp': [22, 24, 25, 26, 27, 28],
    'Humidity': [50, 45, 40, 35, 30, 25],
    'Departure_Time': [6, 9, 12, 15, 18, 21],
    'Optimal_Indoor_Adjustment': [1.2, 1.5, 1.8, 2.0, 2.3, 2.5]
}

# Convert to DataFrame
df = pd.DataFrame(data)

# Step 2: Preprocess Data
def preprocess_data(df):
    df = df.dropna()  # Remove missing values
    df = df.astype({'Outdoor_Temp': 'float', 'Indoor_Temp': 'float', 'Humidity': 'float', 'Departure_Time': 'float'})
    return df

df = preprocess_data(df)

# Step 3: Train the AI Model
def train_model(df):
    X = df[['Outdoor_Temp', 'Indoor_Temp', 'Humidity', 'Departure_Time']]
    y = df['Optimal_Indoor_Adjustment']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"Model Trained Successfully!\nMean Squared Error: {mse}\nR² Score: {r2}")
    return model, X_test, y_test, y_pred

model, X_test, y_test, y_pred = train_model(df)

# Step 4: Make Predictions
def predict_temperature_adjustment(model, outdoor_temp, indoor_temp, humidity, departure_time):
    new_data = pd.DataFrame({
        'Outdoor_Temp': [outdoor_temp],
        'Indoor_Temp': [indoor_temp],
        'Humidity': [humidity],
        'Departure_Time': [departure_time]
    })
    prediction = model.predict(new_data)[0]
    print(f"Recommended Indoor Temperature Adjustment: {prediction}°C")
    return prediction

# Example Prediction
predict_temperature_adjustment(model, outdoor_temp=10, indoor_temp=25, humidity=50, departure_time=8)

# Step 5: Visualization
def visualize_results(y_test, y_pred):
    plt.figure(figsize=(8, 5))
    plt.scatter(y_test, y_pred, color='blue', label='Predicted vs Actual')
    plt.plot([min(y_test), max(y_test)], [min(y_test), max(y_test)], linestyle='dashed', color='red', label='Perfect Fit')
    plt.xlabel('Actual Optimal Adjustment')
    plt.ylabel('Predicted Optimal Adjustment')
    plt.title('Model Prediction Performance')
    plt.legend()
    plt.grid()
    plt.show()

# Call Visualization Function
visualize_results(y_test, y_pred)


#Creates a small dataset (simulating different climate conditions).
#Preprocesses the data (handling missing values & setting correct types).
#Trains a Random Forest Regressor to predict indoor temperature adjustments.
#Evaluates the model (MSE, R² Score).
#Allows real-time predictions for new conditions.
#Visualizes predictions vs actual values to assess accuracy.
