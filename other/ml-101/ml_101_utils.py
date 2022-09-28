from functools import reduce
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
parsyl_blue = '#29ACF0'
dark_navy = '#063554'
charcoal_blue = '#42718D'
goldenrod = '#FCD873'
colors = [parsyl_blue,dark_navy,charcoal_blue,goldenrod]
matplotlib.rcParams['axes.prop_cycle'] = matplotlib.cycler(color=colors) 
matplotlib.rcParams['savefig.transparent']=True
matplotlib.rcParams['savefig.facecolor']='white'

def generate_data(n0, n1, x0, x1, y0, y1, x0scl, x1scl, y0scl, y1scl,
seed=2938928989) :
    """
    generate data with centers (x0,y0) and (x1,y1) and 
    exponential scale (x0scl, y0scl) and (x1scl, y1scl)
    """
    rs = np.random.RandomState(seed=seed)
    data = pd.DataFrame(
        {
            'x':np.concatenate(
                (
                    x0 + (
                        rs.choice(np.array([-1,1]), n0) 
                        * rs.exponential(scale=x0scl, size=n0)
                    ),
                    x1 + (
                        rs.choice(np.array([-1,1]), n1)
                        * rs.exponential(scale=x1scl, size=n1)
                    ) 
                )
            ),
            'y':np.concatenate(
                (
                    y0 + (
                        rs.choice(np.array([-1,1]), n0)
                        * rs.exponential(scale=y0scl, size=n0)
                    ),
                    y1 + (
                        rs.choice(np.array([-1,1]), n1)
                        * rs.exponential(scale=y1scl, size=n1)
                    ) 
                )
            ),
            'classification':np.concatenate(
                (
                    np.zeros(n0),
                    np.ones(n1)
                )
            )
        }
    )
    return data

def plot_decision_boundaries(X, y, model_class, alpha=0.6, **model_params):
    """
    https://github.com/tirthajyoti/Machine-Learning-with-Python/blob/master/Utilities/ML-Python-utils.py
    Function to plot the decision boundaries of a classification model.
    This uses just the first two columns of the data for fitting 
    the model as we need to find the predicted value for every point in 
    scatter plot.
    Arguments:
            X: Feature data as a NumPy-type array.
            y: Label data as a NumPy-type array.
            model_class: A Scikit-learn ML estimator class 
            e.g. GaussianNB (imported from sklearn.naive_bayes) or
            LogisticRegression (imported from sklearn.linear_model)
            **model_params: Model parameters to be passed on to the ML estimator
    
    Typical code example:
            plt.figure()
            plt.title("KNN decision boundary with neighbros: 5",fontsize=16)
            plot_decision_boundaries(X_train,y_train,KNeighborsClassifier,n_neighbors=5)
            plt.show()
    """
    try:
        X = np.array(X)
        y = np.array(y).flatten()
    except:
        print("Coercing input data to NumPy arrays failed")
    # Reduces to the first two columns of data
    reduced_data = X[:, :2]
    # Instantiate the model object
    model = model_class(**model_params)
    # Fits the model with the reduced data
    model.fit(reduced_data, y)

    # Step size of the mesh. Decrease to increase the quality of the VQ.
    h = .02     # point in the mesh [x_min, m_max]x[y_min, y_max].    

    # Plot the decision boundary. For that, we will assign a color to each
    x_min, x_max = reduced_data[:, 0].min() - 1, reduced_data[:, 0].max() + 1
    y_min, y_max = reduced_data[:, 1].min() - 1, reduced_data[:, 1].max() + 1
    # Meshgrid creation
    xx, yy = np.meshgrid(np.arange(x_min, x_max, h), np.arange(y_min, y_max, h))

    # Obtain labels for each point in mesh using the model.
    Z = model.predict(np.c_[xx.ravel(), yy.ravel()])    

    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
    xx, yy = np.meshgrid(np.arange(x_min, x_max, 0.1),
                         np.arange(y_min, y_max, 0.1))

    # Predictions to obtain the classification results
    Z = model.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)

    # Plotting
    plt.scatter(X[:, 0], X[:, 1], c=y, alpha=alpha,)
    plt.contour(xx, yy, Z, alpha=0.2,colors=[parsyl_blue])
    return plt,model

def plot_decision_boundaries_proba(X, y, model_class, alpha=0.6, **model_params):
    """
   
    """
    try:
        X = np.array(X)
        y = np.array(y).flatten()
    except:
        print("Coercing input data to NumPy arrays failed")
    # Reduces to the first two columns of data
    reduced_data = X[:, :2]
    # Instantiate the model object
    model = model_class(**model_params)
    # Fits the model with the reduced data
    model.fit(reduced_data, y)

    # Step size of the mesh. Decrease to increase the quality of the VQ.
    h = .02     # point in the mesh [x_min, m_max]x[y_min, y_max].    

    # Plot the decision boundary. For that, we will assign a color to each
    x_min, x_max = reduced_data[:, 0].min() - 1, reduced_data[:, 0].max() + 1
    y_min, y_max = reduced_data[:, 1].min() - 1, reduced_data[:, 1].max() + 1
    # Meshgrid creation
    xx, yy = np.meshgrid(np.arange(x_min, x_max, h), np.arange(y_min, y_max, h))

    # Obtain labels for each point in mesh using the model.
    Z = model.predict_proba(np.c_[xx.ravel(), yy.ravel()])[:,1]    

    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
    xx, yy = np.meshgrid(np.arange(x_min, x_max, 0.1),
                         np.arange(y_min, y_max, 0.1))

    # Predictions to obtain the classification results
    Z = model.predict_proba(np.c_[xx.ravel(), yy.ravel()])[:,1].reshape(xx.shape)

    # Plotting
    plt.scatter(X[:, 0], X[:, 1], c=y, alpha=alpha,)
    plt.contourf(xx, yy, Z, alpha=0.2,levels=np.arange(0,1,0.1))
    return plt,model

def generate_regression_data(fnc, sd, n=80, seed=982732121) : 
    """
    make a set of random data with relation by y~=fnc(x)
    """
    rs = np.random.RandomState(seed=seed)
    x = rs.uniform(-4,4,n)
    y = np.vectorize(fnc)(x) + rs.normal(0,sd,n)
    return pd.DataFrame({'x':x,'y':y})

def plot_regression_fit(X, y, model_class, alpha=0.6, **model_params) : 
    try:
        X = np.array(X)
        y = np.array(y).flatten()
    except:
        print("Coercing input data to NumPy arrays failed")
    # Reduces to the first two columns of data
    try : 
        reduced_data = X[:, -1].reshape(-1,1)
    except : 
        reduced_data = X.reshape(-1,1)
    # Instantiate the model object
    model = model_class(**model_params)
    # Fits the model with the reduced data
    model.fit(reduced_data, y)

    # Step size of the mesh. Decrease to increase the quality of the VQ.
    h = .02     # point in the mesh [x_min, m_max]x[y_min, y_max].    

    # Plot the decision boundary. For that, we will assign a color to each
    x_min, x_max = reduced_data[:, 0].min() - 1, reduced_data[:, 0].max() + 1
    xx = np.arange(x_min, x_max, 0.1)
    yy = model.predict(xx.reshape(-1,1))
    plt.scatter(reduced_data, y, alpha=alpha)
    plt.plot(xx,yy, alpha=0.4, color='black')
    return plt, model