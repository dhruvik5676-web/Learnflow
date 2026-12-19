
import os
import re
import joblib

from functools import lru_cache
from django.utils.text import slugify
from apps.curriculum.models import Tag


MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "ml_models",
    "tagger_model.joblib"
)


# Exact subject keywords
TAG_KEYWORDS = {
    "Python": [
        "python", "variables", "loops", "functions",
        "lists", "tuples", "dictionaries"
    ],
    "Django": [
        "django", "models", "views", "templates",
        "serializers", "migrations"
    ],
    "JavaScript": [
        "javascript", "node.js", "react", "dom"
    ],
    "HTML": ["html", "html5"],
    "CSS": ["css", "styling", "flexbox"],
    "Bootstrap": ["bootstrap"],
    "SQL": [
        "sql", "mysql", "sqlite", "postgresql",
        "queries", "joins"
    ],
    "Database": [
        "database", "databases", "tables",
        "normalization", "primary key"
    ],
    "Java": [
        "java", "jvm", "java programming",
        "constructors"
    ],
    "OOP": [
        "oop", "object oriented", "inheritance",
        "polymorphism", "encapsulation"
    ],
    "C Programming": [
        "c programming", "pointers", "arrays"
    ],
    "Machine Learning": [
        "machine learning", "classification",
        "regression", "prediction"
    ],
    "Artificial Intelligence": [
        "artificial intelligence", "deep learning",
        "neural networks"
    ],
    "Data Science": [
        "data science", "pandas", "numpy",
        "data analysis", "statistics"
    ],
    "Visualization": [
        "matplotlib", "seaborn", "visualization",
        "charts", "graphs"
    ],
    "Web Development": [
        "web development", "frontend",
        "backend", "website"
    ],
}


@lru_cache(maxsize=1)
def load_ai_model():
    if not os.path.exists(MODEL_PATH):
        return None

    return joblib.load(MODEL_PATH)


def keyword_tags(text):
    text = text.lower()
    detected = []

    for tag_name, keywords in TAG_KEYWORDS.items():
        for keyword in keywords:
            pattern = r"\b" + re.escape(keyword.lower()) + r"\b"

            if re.search(pattern, text):
                detected.append(tag_name)
                break

    return detected


def predict_tags(text):
    text = str(text).strip()

    if not text:
        return []

    # Start with exact keyword matches
    detected = keyword_tags(text)

    try:
        bundle = load_ai_model()

        if bundle is not None:
            model = bundle["model"]
            binarizer = bundle["label_binarizer"]

            probabilities = model.predict_proba([text])[0]

            ml_predictions = [
                label
                for label, score in zip(
                    binarizer.classes_,
                    probabilities
                )
                if float(score) >= 0.30
            ]

            # Add ML predictions without duplicates
            for label in ml_predictions:
                if label not in detected:
                    detected.append(label)

    except (OSError, ValueError, KeyError, AttributeError):
        pass

    return detected[:5]


def generate_tags(text):
    detected_names = predict_tags(text)
    detected_tags = []

    for tag_name in detected_names:
        tag, created = Tag.objects.get_or_create(
            slug=slugify(tag_name),
            defaults={"name": tag_name}
        )

        detected_tags.append(tag)

    return detected_tags


def tag_course(course):
    text = f"{course.title} {course.description}"
    tags = generate_tags(text)
    course.tags.add(*tags)
    return tags


def tag_lesson(lesson):
    text = (
        f"{lesson.title} "
        f"{lesson.description} "
        f"{lesson.content}"
    )

    tags = generate_tags(text)
    lesson.tags.add(*tags)
    return tags
