import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer


class RemovePass(SuiteTransformer):
    """
    Remove Pass keywords from source

    If a statement is syntactically necessary, use an empty expression instead
    """

    def __call__(self, node):
        return self.visit(node)

    def suite(self, node_list, parent):
        """Remove Pass statements from the suite"""
        # Filter out pass statements
        new_node_list = [self.visit(node) for node in node_list if not isinstance(node, ast.Pass)]
    
        # If we removed all statements, we need to keep something for syntactic validity
        if not new_node_list and node_list:
            # Replace with an empty expression
            new_node_list = [ast.Expr(value=ast.Constant(value=None))]
    
        return new_node_list
