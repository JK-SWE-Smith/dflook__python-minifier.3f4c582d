import sys

import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer
from python_minifier.util import is_constant_node


class RemoveExplicitReturnNone(SuiteTransformer):
    def __call__(self, node):
        return self.visit(node)

    def visit_Return(self, node):
        assert isinstance(node, ast.Return)

        # Transform `return None` -> `return`

        if sys.version_info < (3, 4) and isinstance(node.value, ast.Name) and node.value.id == 'None':
            node.value = None

        elif sys.version_info >= (3, 4) and is_constant_node(node.value, ast.NameConstant) and node.value.value is None:
            node.value = None

        return node

    def visit_FunctionDef(self, node):
        """Remove explicit return None from function definitions"""
        # First, visit all children (including the function body)
        self.generic_visit(node)
    
        # Check if the function body ends with 'return None' (which would be 'return' after transformation)
        # and remove it since it's redundant
        if node.body and isinstance(node.body[-1], ast.Return):
            last_stmt = node.body[-1]
            # After visit_Return transforms 'return None' to 'return', 
            # the value becomes None
            if last_stmt.value is None:
                # Remove the trailing 'return' statement
                node.body.pop()
    
        return node
