import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer


class RemoveAsserts(SuiteTransformer):
    """
    Remove assert statements

    If a statement is syntactically necessary, use an empty expression instead
    """

    def __call__(self, node):
        return self.visit(node)

    def suite(self, node_list, parent):
        """Remove assert statements"""
        # Filter out assert statements
        new_node_list = [node for node in node_list if not isinstance(node, ast.Assert)]
    
        # If all statements were removed, add a Pass to maintain syntax
        if not new_node_list:
            new_node_list.append(ast.Pass())
    
        return new_node_list
