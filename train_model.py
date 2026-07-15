from sklearn.tree import DecisionTreeClassifier
import pickle

# Sample training data
X = [
    [20, 5, 30],
    [50, 10, 90],
    [80, 5, 120],
    [30, 8, 45],
    [100, 15, 180],
    [40, 6, 60],
    [70, 12, 150]
]

# Risk labels
# 0 = Low Risk
# 1 = Medium Risk
# 2 = High Risk
y = [0, 1, 2, 0, 2, 1, 2]

# Train model
model = DecisionTreeClassifier()
model.fit(X, y)

# Save model
with open("project_risk_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("Model saved successfully as project_risk_model.pkl")