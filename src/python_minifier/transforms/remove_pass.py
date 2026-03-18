import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer


class RemovePass(SuiteTransformer):
    """
    Remove Pass keywords from source

    If a statement is syntactically necessary, use an empty expression instead
    """

    def __call__(self, node):
        """Remove Pass statements from the AST."""
        return self.visit(node)

    def suite(self, node_list, parent):
        """Remove Pass statements from a suite.
        
        If a suite becomes empty after removing Pass statements, 
        replace with an empty expression to maintain syntactic validity.
        """
        # Filter out Pass nodes
        new_node_list = [stmt for stmt in node_list if not isinstance(stmt, ast.Pass)]
        
        # If we removed some Pass statements and the suite is now empty,
        # we need to add an empty expression to make it syntactically valid
        if len(new_node_list) < len(node_list) and len(new_node_list) == 0:
            # Add an empty expression statement
            new_node_list.append(ast.Expr(value=ast.Constant(value=None)))
        
        return new_node_list
