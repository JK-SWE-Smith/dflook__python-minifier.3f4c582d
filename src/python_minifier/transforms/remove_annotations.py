import sys

import python_minifier.ast_compat as ast
from python_minifier.ast_annotation import get_parent

from python_minifier.transforms.remove_annotations_options import RemoveAnnotationsOptions
from python_minifier.transforms.suite_transformer import SuiteTransformer


class RemoveAnnotations(SuiteTransformer):
    """
    Remove type annotations from source
    """

    def __init__(self, options):
        """TODO: Implement this function"""
        super(RemoveAnnotations, self).__init__(options)

    def __call__(self, node):
        """TODO: Implement this function"""
        return self.visit(node)

    def visit_FunctionDef(self, node):
        """TODO: Implement this function"""
        # Remove the return type annotation
        node.returns = None
        return self.generic_visit(node)

    def visit_arguments(self, node):
        """TODO: Implement this function"""
        # Remove annotations from all arguments
        for arg in node.args:
            self.visit(arg)
        # Also handle posonlyargs, kwonlyargs, kwarg, vararg if they exist
        for arg in getattr(node.args, 'posonlyargs', []) or []:
            self.visit(arg)
        for arg in getattr(node.args, 'kwonlyargs', []) or []:
            self.visit(arg)
        if getattr(node.args, 'kwarg', None):
            self.visit(node.args.kwarg)
        if getattr(node.args, 'vararg', None):
            self.visit(node.args.vararg)
        return node

    def visit_arg(self, node):
        """TODO: Implement this function"""
        # Remove the annotation from the argument
        node.annotation = None
        return node

    def visit_AnnAssign(self, node):
        """TODO: Implement this function"""
        # For annotated assignments like "x: int = 5"
        # We need to remove the annotation and keep just the value if there's no simple target
        # If there's a value, convert to simple assignment
        # If there's no value, remove the annotation part
        
        if node.value is None:
            # No value assigned, just remove the annotation
            # This becomes a simple Name or similar target
            # We need to convert this to a simple assignment or remove it
            # For now, we'll just remove the annotation
            node.annotation = None
            return node
        else:
            # There's a value, so we keep the assignment but remove the annotation
            # We need to convert this to a simple Assign node
            # Create a simple assignment from the target
            target = node.target
            value = node.value
            
            # Create a new Assign node
            assign = ast.Assign()
            assign.targets = [target]
            assign.value = value
            assign.lineno = node.lineno
            assign.col_offset = node.col_offset
            assign.end_lineno = getattr(node, 'end_lineno', None)
            assign.end_col_offset = getattr(node, 'end_col_offset', None)
            
            # Copy parent info
            parent = get_parent(node)
            if parent:
                set_parent(assign, parent)
            
            return assign
