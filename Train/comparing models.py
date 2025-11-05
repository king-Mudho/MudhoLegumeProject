import matplotlib.pyplot as plt

# Accuracy and loss values for Model 1
accuracy_model1 = 0.85
loss_model1 = 0.4

# Accuracy and loss values for Model 2
accuracy_model2 = 0.82
loss_model2 = 0.35

# Names for the models
model_names = ['CNN', 'MobileNetV2']

# Accuracy comparison
plt.figure(figsize=(10, 5))
plt.subplot(1, 2, 1)
plt.bar(model_names, [accuracy_model1, accuracy_model2], color=['blue', 'orange'])
plt.xlabel('Models')
plt.ylabel('Accuracy')
plt.title('Accuracy Comparison')

# Loss comparison
plt.subplot(1, 2, 2)
plt.bar(model_names, [loss_model1, loss_model2], color=['blue', 'orange'])
plt.xlabel('Models')
plt.ylabel('Loss')
plt.title('Loss Comparison')

plt.tight_layout()
plt.show()
