import sys

import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer
from python_minifier.util import is_constant_node


class RemoveExplicitReturnNone(SuiteTransformer):

    def __call__(self, node):
        """Visit the AST and apply the transformation."""
        return self.visit(node)

    def visit_Return(self, node):
        """Handle Return nodes."""
        return node

    def visit_FunctionDef(self, node):
        """Remove explicit return None at the end of function bodies."""
        # First, visit nested functions
        self.generic_visit(node)
        
        # Check if the last statement is a return None
        if node.body and isinstance(node.body[-1], ast.Return):
            last_return = node.body[-1]
            # Check if it's returning None (either explicit None or just return without value)
            if last_return.value is None or (is_constant_node(last_return.value) and last_return.value.value is None):
                # Remove the return None statement
                node.body.pop()
        
        return node
