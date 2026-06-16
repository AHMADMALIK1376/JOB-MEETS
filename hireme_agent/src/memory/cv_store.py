_cv = None

def save_cv(cv_dict):
    global _cv
    _cv = cv_dict

def get_cv():
    return _cv

def clear_cv():
    global _cv
    _cv = None

def is_cv_loaded():
    return _cv is not None
