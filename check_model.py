
import pickle
import inspect
from xgboost.sklearn import XGBModel, XGBClassifier

# Load the original saved model
with open('model/xg.pckl', 'rb') as f:
    m = pickle.load(f)

# Check and fill missing attributes using installed defaults
for cls in (XGBModel, XGBClassifier):
    parameters = inspect.signature(cls.__init__).parameters

    for name, parameter in parameters.items():
        if name == 'self' or name in ('args', 'kwargs'):
            continue

        if not hasattr(m, name):
            if parameter.default is not inspect.Parameter.empty:
                setattr(m, name, parameter.default)

# Compatibility setting
m.use_label_encoder = False

# Check results
missing = [
    name
    for name in inspect.signature(XGBModel.__init__).parameters
    if name not in ('self', 'args', 'kwargs') and not hasattr(m, name)
]

print("Missing attributes:", missing)

try:
    params = m.get_params()
    print("get_params test: SUCCESS")
    print("Number of parameters:", len(params))
except Exception as e:
    print("get_params test: FAILED")
    print("Error:", repr(e))
