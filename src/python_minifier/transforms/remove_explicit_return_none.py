import sys

import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer
from python_minifier.util import is_constant_node


class RemoveExplicitReturnNone(SuiteTransformer):
    def __call__(self, node):
        return self.visit(node)

    def visit_Return(self, node):
        """TODO: Implement this function"""
        if node.value is not None and is_constant_node(node.value, None):
            node.value = None
        return node

    def visit_FunctionDef(self, node):
        assert isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))

        node.body = [self.visit(a) for a in node.body]

        # Remove an explicit valueless `return` from the end of a function
        if len(node.body) > 0 and isinstance(node.body[-1], ast.Return) and node.body[-1].value is None:
            node.body.pop()

        # Replace empty suites with `0` expression statements
        if len(node.body) == 0:
            node.body = [self.add_child(ast.Expr(value=ast.Num(0)), parent=node)]

        return node
