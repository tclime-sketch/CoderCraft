from core.runners.python import PythonRunner
from core.runners.c import CRunner
from core.runners.cpp import CppRunner
from core.runners.csharp import CSharpRunner
from core.runners.rust import RustRunner
from core.runners.markup import MarkupRunner


def runner_for(language: str):
    return {
        "python": PythonRunner, "c": CRunner, "cpp": CppRunner,
        "csharp": CSharpRunner, "rust": RustRunner,
        "html": MarkupRunner, "css": MarkupRunner,
    }[language]()
