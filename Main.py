import pandas as pd
import pickle
import numpy as np
import inspect
from xgboost.sklearn import XGBModel
from xgboost import XGBClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import os
#=================flask code starts here
from flask import Flask, render_template, request, redirect, url_for, session,send_from_directory


app = Flask(__name__)
app.secret_key = 'welcome'

dataset = pd.read_csv("Dataset/Combined_Data.csv")
labels = ['Normal', 'CW', 'FGSM', 'JSMA']
dataset.fillna(dataset.mean(), inplace = True)
Y = dataset['attack'].ravel()
Y = Y.astype('int')
dataset.drop(['attack'], axis = 1,inplace=True)
X = dataset.values
indices = np.arange(X.shape[0])
np.random.shuffle(indices)#data shuffling
X = X[indices]
Y = Y[indices]
scaler = StandardScaler()
X = scaler.fit_transform(X)#dataset normalization uisng standard scaler
data = np.load("model/data.npy", allow_pickle=True)
X_train, X_test, y_train, y_test = data
hybrid_features = np.load("model/hybrid_features.npy", allow_pickle=True)
combined_X_train, combined_X_test = hybrid_features
f = open('model/xg.pckl', 'rb')
xg_cls = pickle.load(f)
f.close()

for cls in (XGBModel, XGBClassifier):
    parameters = inspect.signature(cls.__init__).parameters

    for name, parameter in parameters.items():
        if name == 'self' or name in ('args', 'kwargs'):
            continue

        if not hasattr(xg_cls, name):
            if parameter.default is not inspect.Parameter.empty:
                setattr(xg_cls, name, parameter.default)

xg_cls.use_label_encoder = False
f = open('model/gb.pckl', 'rb')
gb_cls = pickle.load(f)
f.close()

@app.route('/Predict', methods=['GET', 'POST'])
def predictView():
    return render_template('Predict.html', msg='')

@app.route('/index', methods=['GET', 'POST'])
def index():
    return render_template('index.html', msg='')

@app.route('/UserLogin', methods=['GET', 'POST'])
def UserLogin():
    return render_template('UserLogin.html', msg='')

@app.route('/UserLoginAction', methods=['GET', 'POST'])
def UserLoginAction():
    if request.method == 'POST' and 't1' in request.form and 't2' in request.form:
        user = request.form['t1']
        password = request.form['t2']
        if user == "admin" and password == "admin":
            return render_template('UserScreen.html', msg="<font size=3 color=blue>Welcome "+user+"</font>")
        else:
            return render_template('UserLogin.html', msg="<font size=3 color=red>Invalid login details</font>")

@app.route('/Logout')
def Logout():
    return render_template('index.html', msg='')

@app.route('/PredictAction', methods=['GET', 'POST'])
def PredictAction():
    if request.method == 'POST':
        global xg_cls, labels, gb_cls, scaler
        output = '<table border=1 align=center width=100%><tr>'
        output += '<th><font size="3" color="black">Test Data</font></th>'
        output += '<th><font size="3" color="blue">Predicted Domain Name Tunnel Attack</font></th></tr>'
        testData = pd.read_csv("Dataset/testData.csv")#load test data
        data = testData.values
        testData.fillna(dataset.mean(), inplace = True)#reaplce missing values with mean
        testData = testData.values
        testData = scaler.transform(testData)#normalized test data
        gb_feature = gb_cls.predict(testData) #apply gradient boosting to get ML predicted features
        testData = np.column_stack((testData, gb_feature))#add gradient boosting features to training data
        predict = xg_cls.predict(testData)#apply extension xgboost model to predict DNS attack names
        for i in range(len(predict)): #displaying all predicted queries output
            output += "<tr>"
            output += '<td><font size="3" color="black">'+str(data[i])+'</font></td>'
            output += '<td><font size="4" color="black">'+labels[predict[i]]+'</font></td></tr>' 
        output += "</table><br/><br/><br/><br/>"             
        return render_template('UserScreen.html', msg=output)

if __name__ == '__main__':
    app.run(debug=True)    
