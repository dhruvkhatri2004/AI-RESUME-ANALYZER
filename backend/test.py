import fastapi, pdfplumber, spacy, nltk, sklearn, pandas

nlp = spacy.load("en_core_web_sm")
doc = nlp("Dhruv is a Python developer skilled in machine learning")
print("Tokens:", [t.text for t in doc])
print("Libraries working correctly!")