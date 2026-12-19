
import os
import joblib

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import MultiLabelBinarizer


# AI Tagging Training Dataset
training_data = [

    # Python
    ("Python variables data types operators", ["Python", "Programming"]),
    ("Python loops for while break continue", ["Python", "Programming"]),
    ("Python functions arguments return values", ["Python", "Programming"]),
    ("Python lists tuples sets dictionaries", ["Python", "Programming"]),
    ("Python file handling exception handling", ["Python", "Programming"]),
    ("Python classes objects inheritance polymorphism", ["Python", "OOP"]),
    ("Python modules packages and libraries", ["Python", "Programming"]),

    # Django
    ("Django models database ORM migrations", ["Django", "Python", "Web Development"]),
    ("Django views URL routing templates", ["Django", "Python", "Web Development"]),
    ("Django forms authentication login registration", ["Django", "Python", "Web Development"]),
    ("Django admin dashboard management", ["Django", "Python", "Web Development"]),
    ("Django REST framework API serializers", ["Django", "Python", "Web Development"]),

    # SQL and Database
    ("SQL database tables queries", ["SQL", "Database"]),
    ("SQL select insert update delete commands", ["SQL", "Database"]),
    ("SQL joins primary key foreign key", ["SQL", "Database"]),
    ("SQL group by having order by", ["SQL", "Database"]),
    ("MySQL relational database management", ["SQL", "Database"]),
    ("SQLite database CRUD operations", ["SQL", "Database"]),
    ("Database normalization first second third normal form", ["Database", "SQL"]),

    # JavaScript
    ("JavaScript variables arrays objects functions", ["JavaScript", "Web Development"]),
    ("JavaScript DOM events and event listeners", ["JavaScript", "Web Development"]),
    ("JavaScript promises async await", ["JavaScript", "Web Development"]),
    ("React components props state hooks", ["JavaScript", "Web Development"]),
    ("Node.js backend server API development", ["JavaScript", "Web Development"]),

    # HTML
    ("HTML headings paragraphs links images", ["HTML", "Web Development"]),
    ("HTML forms input buttons tables", ["HTML", "Web Development"]),
    ("HTML5 semantic elements webpage structure", ["HTML", "Web Development"]),

    # CSS and Bootstrap
    ("CSS selectors properties colors fonts", ["CSS", "Web Development"]),
    ("CSS flexbox grid positioning layouts", ["CSS", "Web Development"]),
    ("CSS media queries responsive website design", ["CSS", "Web Development"]),
    ("Bootstrap grid navbar buttons components", ["CSS", "Bootstrap", "Web Development"]),
    ("Bootstrap responsive cards forms containers", ["CSS", "Bootstrap", "Web Development"]),

    # Machine Learning
    ("Machine learning supervised learning", ["Machine Learning", "Artificial Intelligence"]),
    ("Machine learning classification regression", ["Machine Learning", "Artificial Intelligence"]),
    ("Decision trees random forests prediction", ["Machine Learning", "Artificial Intelligence"]),
    ("K nearest neighbors support vector machine", ["Machine Learning", "Artificial Intelligence"]),
    ("Model training testing accuracy evaluation", ["Machine Learning", "Artificial Intelligence"]),

    # Artificial Intelligence
    ("Artificial intelligence neural networks", ["Artificial Intelligence", "Machine Learning"]),
    ("Deep learning neural networks algorithms", ["Artificial Intelligence", "Machine Learning"]),
    ("Natural language processing computer vision", ["Artificial Intelligence"]),
    ("AI intelligent agents knowledge representation", ["Artificial Intelligence"]),

    # Data Science
    ("Data science data analysis exploration", ["Data Science"]),
    ("Pandas DataFrame data cleaning filtering", ["Data Science", "Python"]),
    ("NumPy arrays mathematical operations", ["Data Science", "Python"]),
    ("Matplotlib charts graphs visualization", ["Data Science", "Visualization"]),
    ("Seaborn statistical data visualization plots", ["Data Science", "Visualization"]),
    ("Statistics probability mean median standard deviation", ["Data Science"]),
    ("Data preprocessing missing values analysis", ["Data Science", "Python"]),

    # Other Programming
    ("Java classes objects inheritance polymorphism", ["Java", "OOP"]),
    ("Java constructors interfaces exception handling", ["Java", "OOP"]),
    ("C programming pointers arrays structures", ["C Programming", "Programming"]),
    ("C programming loops functions variables", ["C Programming", "Programming"]),
]


# Prepare training data
texts = [item[0] for item in training_data]
labels = [item[1] for item in training_data]

# Convert labels into numerical format
mlb = MultiLabelBinarizer()
y = mlb.fit_transform(labels)

# Create AI classification pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
    ("classifier", OneVsRestClassifier(
        LogisticRegression(max_iter=2000)
    ))
])

# Train model
model.fit(texts, y)

# Save trained model
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "tagger_model.joblib")

joblib.dump({
    "model": model,
    "label_binarizer": mlb
}, model_path)

print("AI Tagging Model Trained Successfully!")
print("Total Training Examples:", len(training_data))
print("Total Available Tags:", len(mlb.classes_))
print("Available Tags:", list(mlb.classes_))
print("Model saved at:", model_path)
