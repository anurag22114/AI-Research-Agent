from langchain.tools import tool


@tool
def calculator(expression: str) -> str:
    """
    Calculate a mathematical expression.
    """
    try:
        result = eval(
            expression,
            {"__builtins__": {}},
            {}
        )
        return str(result)
    except Exception:
        return "Invalid mathematical expression."
    
@tool
def word_count(text: str) -> str:
    """
    Count the number of words in a text.
    """
    return str(len(text.split()))