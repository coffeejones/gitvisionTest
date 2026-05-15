def greet(name):
    return f"Hello, {name}!"


def add(a, b):
    return a + b


def is_even(n):
    if n is None:
        return False
    if not isinstance(n, int):
        raise TypeError("must be int")
    if n < 0:
        n = abs(n)
    if n % 2 == 0:
        return True
    return False
