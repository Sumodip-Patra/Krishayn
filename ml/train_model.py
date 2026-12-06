import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

CROPS= ["cotton","rice","maize","pigeonpeas","chickpea","mungbean","blackgram","orange","watermelon"]

df= pd.read_csv("ml/data/Crop_recommendation.csv")
df = df[df["label"].isin(CROPS)]

features= ["N","P","K","temperature","humidity","ph","rainfall"]
X= df[features]
y= df["label"]

X_train, X_test,y_train, y_test = train_test_split(X,y,test_size=0.2,random_state=42)
model= RandomForestClassifier(n_estimators=100,random_state=42)
model.fit(X_train,y_train)

acc = accuracy_score(y_test, model.predict(X_test))
print(f"Model accuracy on 9 Nagpur crops: {acc:.2%}")

joblib.dump(model,"ml/crop_model.pkl")
print("Saved ml/crop_model.pkl")