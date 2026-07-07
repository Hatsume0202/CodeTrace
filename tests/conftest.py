"""Sample Python code snippets for reuse across tests."""

SIMPLE_FUNC = """def add(a, b):
    return a + b
"""

AI_LIKE_CODE = '''def calculate_average_score(scores: list[float]) -> float:
    """Calculate the average score from a list of scores.

    Parameters:
        scores: A list of floating-point numbers representing scores.

    Returns:
        The arithmetic mean of the input scores.

    Raises:
        ValueError: If the scores list is empty.
    """
    if not scores:
        raise ValueError("Scores list cannot be empty")
    if len(scores) == 0:
        return 0.0
    total: float = sum(scores)
    count: int = len(scores)
    result: float = total / count
    return result
'''

CODE_WITH_LICENSE = '''# MIT License
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files...

def hello():
    print("Hello, World!")
'''

EMPTY_CODE = ""

SIMPLE_PRINT = 'print("hello")'

HIGHLY_NESTED_CODE = """def outer():
    def inner():
        for i in range(10):
            if i > 5:
                while i < 8:
                    try:
                        with open("/dev/null"):
                            pass
                    except:
                        pass
    return inner()
"""

CODE_WITH_COMPREHENSIONS = """def process():
    squares = [x*x for x in range(10)]
    evens = [x for x in range(20) if x % 2 == 0]
    matrix = [[i+j for j in range(3)] for i in range(3)]
    return squares, evens, matrix
"""

CODE_WITH_TYPE_ANNOTATIONS = """def greet(name: str, age: int) -> str:
    return f"{name} is {age} years old"

def add(a: int, b: int) -> int:
    return a + b

x: int = 5
y: str = "hello"
"""

CODE_WITH_MANY_COMMENTS = """# This is a comment
# Another comment
# Yet another comment

def foo():
    # inline comment
    pass

# Final comment
"""

MIT_LICENSE_TEXT = '''MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''

GPL_LICENSE_TEXT = '''GNU GENERAL PUBLIC LICENSE
Version 3, 29 June 2007

Copyright (C) 2007 Free Software Foundation, Inc. <https://fsf.org/>
Everyone is permitted to copy and distribute verbatim copies
of this license document, but changing it is not allowed.
'''

SPDX_CODE = '''# SPDX-License-Identifier: MIT
def foo():
    pass
'''

NO_LICENSE_CODE = '''def foo():
    pass
'''
