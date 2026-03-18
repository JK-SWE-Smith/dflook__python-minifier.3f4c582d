"""
Remove Call nodes that are only used to raise exceptions with no arguments

If a Raise statement is used on a Name and the name refers to an exception, it is automatically instantiated with no arguments
We can remove any Call nodes that are only used to raise exceptions with no arguments and let the Raise statement do the instantiation.
When printed, this essentially removes the brackets from the exception name.

We can't generally know if a name refers to an exception, so we only do this for builtin exceptions
"""

import sys

import python_minifier.ast_compat as ast
from python_minifier.ast_annotation import get_parent, set_parent

from python_minifier.rename.binding import BuiltinBinding


# These are always exceptions, in every version of python
builtin_exceptions = [
    'SyntaxError', 'Exception', 'ValueError', 'BaseException', 'MemoryError', 'RuntimeError', 'DeprecationWarning', 'UnicodeEncodeError', 'KeyError', 'LookupError', 'TypeError', 'BufferError',
    'ImportError', 'OSError', 'StopIteration', 'ArithmeticError', 'UserWarning', 'PendingDeprecationWarning', 'RuntimeWarning', 'IndentationError', 'UnicodeTranslateError', 'UnboundLocalError',
    'AttributeError', 'EOFError', 'UnicodeWarning', 'BytesWarning', 'NameError', 'IndexError', 'TabError', 'SystemError', 'OverflowError', 'FutureWarning', 'SystemExit', 'Warning',
    'FloatingPointError', 'ReferenceError', 'UnicodeError', 'AssertionError', 'SyntaxWarning', 'UnicodeDecodeError', 'GeneratorExit', 'ImportWarning', 'KeyboardInterrupt', 'ZeroDivisionError',
    'NotImplementedError'
]

# These are exceptions only in python 2.7
builtin_exceptions_2_7 = [
    'IOError',
    'StandardError',
    'EnvironmentError',
    'VMSError',
    'WindowsError'
]

# These are exceptions in 3.3+
builtin_exceptions_3_3 = [
    'ChildProcessError',
    'ConnectionError',
    'BrokenPipeError',
    'ConnectionAbortedError',
    'ConnectionRefusedError',
    'ConnectionResetError',
    'FileExistsError',
    'FileNotFoundError',
    'InterruptedError',
    'IsADirectoryError',
    'NotADirectoryError',
    'PermissionError',
    'ProcessLookupError',
    'TimeoutError',
    'ResourceWarning',
]

# These are exceptions in 3.5+
builtin_exceptions_3_5 = [
    'StopAsyncIteration',
    'RecursionError',
]

# These are exceptions in 3.6+
builtin_exceptions_3_6 = [
    'ModuleNotFoundError'
]

# These are exceptions in 3.10+
builtin_exceptions_3_10 = [
    'EncodingWarning'
]

# These are exceptions in 3.11+
builtin_exceptions_3_11 = [
    'BaseExceptionGroup',
    'ExceptionGroup',
    'BaseExceptionGroup',
]


def _remove_empty_call(binding):
    assert isinstance(binding, BuiltinBinding)


def remove_no_arg_exception_call(module):
    """Remove Call nodes that are only used to raise exceptions with no arguments"""
    
    # Combine all builtin exceptions into a single set for efficient lookup
    all_builtin_exceptions = set(builtin_exceptions)
    all_builtin_exceptions.update(builtin_exceptions_2_7)
    all_builtin_exceptions.update(builtin_exceptions_3_3)
    all_builtin_exceptions.update(builtin_exceptions_3_5)
    all_builtin_exceptions.update(builtin_exceptions_3_6)
    all_builtin_exceptions.update(builtin_exceptions_3_10)
    all_builtin_exceptions.update(builtin_exceptions_3_11)
    
    # Iterate through all bindings in the module
    for binding in module.globals.values():
        # Check if this is a BuiltinBinding and its name is a builtin exception
        if isinstance(binding, BuiltinBinding) and binding.name in all_builtin_exceptions:
            _remove_empty_call(binding)
