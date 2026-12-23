import numpy as np, pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer as F, RobustScaler, StandardScaler
from sklearn.linear_model import LogisticRegression as LR
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier as RF, HistGradientBoostingClassifier as HG
from sklearn.tree import DecisionTreeClassifier as DT
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier as KNN
from sklearn.metrics import precision_recall_curve
from tsunami.datos import cargar_train
from tsunami.evaluacion import evaluar_cv
X,y,cv=cargar_train()
d=pd.read_csv("data/dataset_tsunami.csv")
print("positivos fuera de zona:", d[(d.tsunami==1)&~((d.depth<70)&(d.mag>=5.5))][["mag","depth"]].values.tolist())
def v3(X): return np.c_[X.mag, np.log1p(X.depth), X.mag*(X.depth<70)]
def v2(X): return np.c_[X.mag, np.log1p(X.depth)]
def zona(X): return np.c_[X.mag*(X.depth<70)]
def sh(n,m,u=0.5):
    r=evaluar_cv(m,umbral=u); print(f"{n:28s} PR {r['pr_auc']:.3f}±{r['pr_auc_desv']:.3f} ROC {r['roc_auc']:.3f} rec {r['recall']:.3f} prec {r['precision']:.3f} fn {r['fn']} fp {r['fp']}")
lr=lambda **k: LR(max_iter=5000,**k)
sh("dummy",make_pipeline(F(v2),DummyClassifier()))
sh("solo mag*superficial",make_pipeline(F(zona),lr(class_weight="balanced")))
sh("LR 3 vars balanced",make_pipeline(F(v3),RobustScaler(),lr(class_weight="balanced")))
sh("LR 3 vars sin pesos",make_pipeline(F(v3),RobustScaler(),lr()))
sh("LR 3 vars sin pesos u=.2",make_pipeline(F(v3),RobustScaler(),lr()),0.2)
sh("arbol prof3",make_pipeline(F(v2),DT(max_depth=3,class_weight="balanced",random_state=42)))
sh("RF",make_pipeline(F(v2),RF(500,min_samples_leaf=10,random_state=42)))
sh("HGB",make_pipeline(F(v2),HG(max_depth=3,learning_rate=.03,max_iter=200,random_state=42)))
sh("SVM rbf",make_pipeline(F(v2),StandardScaler(),SVC(probability=True,class_weight="balanced",random_state=42)))
sh("KNN 50",make_pipeline(F(v2),StandardScaler(),KNN(50)))
# baseline regla fija
r=((X.depth<70)&(X.mag>=5.5)); print("regla mag>=5.5 & depth<70: rec",(r&(y==1)).sum()/y.sum(),"prec",(r&(y==1)).sum()/r.sum())

# Calibración: probabilidad media predicha frente a la proporción real de positivos
import json, pathlib, tempfile
from sklearn.base import clone
for nombre, pesos in [("balanced", "balanced"), ("sin pesos", None)]:
    m = make_pipeline(F(v3), RobustScaler(), lr(class_weight=pesos))
    oof = np.zeros(len(y))
    for a, b in cv.split():
        oof[b] = clone(m).fit(X.iloc[a], y.iloc[a]).predict_proba(X.iloc[b])[:, 1]
    print(f"calibracion {nombre}: media predicha {oof.mean():.3f} | real {y.mean():.3f} | "
          f"tasa real cuando predice 0.5-0.7: {y[(oof>=.5)&(oof<.7)].mean():.3f}")
