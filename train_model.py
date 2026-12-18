import pandas as pd, joblib, matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

df = pd.read_csv("data_latih.csv")
X, y = df.drop(columns="Label"), df["Label"]
model = DecisionTreeClassifier(max_depth=3, class_weight="balanced", random_state=42)

lipatan = max(2, min(5, y.value_counts().min()))
pred = cross_val_predict(model, X, y, cv=StratifiedKFold(lipatan, shuffle=True, random_state=42))
kelas = ["rendah", "sedang", "tinggi"]
print("Lipatan:", lipatan, "| Akurasi:", round(accuracy_score(y, pred), 3))
print(classification_report(y, pred, labels=kelas, zero_division=0))
print("Confusion matrix (rendah, sedang, tinggi):\n", confusion_matrix(y, pred, labels=kelas))

model.fit(X, y)
joblib.dump(model, "model.pkl")
plt.figure(figsize=(10, 6))
plot_tree(model, feature_names=list(X.columns), class_names=list(model.classes_), filled=True)
plt.savefig("pohon_keputusan.png", dpi=150, bbox_inches="tight")
