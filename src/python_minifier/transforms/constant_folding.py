import math
import sys

import python_minifier.ast_compat as ast
from python_minifier.ast_annotation import get_parent

from python_minifier.ast_compare import compare_ast
from python_minifier.expression_printer import ExpressionPrinter
from python_minifier.transforms.suite_transformer import SuiteTransformer
from python_minifier.util import is_constant_node


def is_foldable_constant(node):
    """
    Check if a node is a constant expression that can participate in folding.

    We can asume that children have already been folded, so foldable constants are either:
    - Simple literals (Num, NameConstant)
    - UnaryOp(USub/Invert) on a Num - these don't fold to shorter forms,
      so they remain after child visiting. UAdd and Not would have been
      folded away since they always produce shorter results.
    """
    if is_constant_node(node, (ast.Num, ast.NameConstant)):
        return True

    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, (ast.USub, ast.Invert)):
            return is_constant_node(node.operand, ast.Num)

    return False


class FoldConstants(SuiteTransformer):
    """
    Fold Constants if it would reduce the size of the source
    """

    def __init__(self):
        SuiteTransformer.__init__(self)

    def fold(self, node):
        """Fold a constant expression if it would reduce the size of the source"""
        if isinstance(node, ast.BinOp):
            # Check if both operands are foldable constants
            if is_foldable_constant(node.left) and is_foldable_constant(node.right):
                # Try to evaluate the expression
                try:
                    unparsed_left = unparse_expression(node.left)
                    unparsed_right = unparse_expression(node.right)
                    unparsed_op = unparse_expression(node)
                    
                    result = safe_eval(unparsed_op)
                    
                    # Create a constant node from the result
                    if isinstance(result, (int, float, complex)):
                        result_node = ast.Num(n=result)
                    elif isinstance(result, bool):
                        result_node = ast.NameConstant(value=result)
                    elif result is None:
                        result_node = ast.NameConstant(value=None)
                    elif isinstance(result, str):
                        result_node = ast.Str(s=result)
                    else:
                        return node
                    
                    # Check if folding would reduce size
                    unparsed_result = unparse_expression(result_node)
                    if len(unparsed_result) < len(unparsed_op):
                        return result_node
                except:
                    pass
        elif isinstance(node, ast.UnaryOp):
            # Check if operand is a foldable constant
            if is_foldable_constant(node.operand):
                # Try to evaluate the expression
                try:
                    unparsed_operand = unparse_expression(node.operand)
                    unparsed_op = unparse_expression(node)
                    
                    result = safe_eval(unparsed_op)
                    
                    # Create a constant node from the result
                    if isinstance(result, (int, float, complex)):
                        result_node = ast.Num(n=result)
                    elif isinstance(result, bool):
                        result_node = ast.NameConstant(value=result)
                    elif result is None:
                        result_node = ast.NameConstant(value=None)
                    elif isinstance(result, str):
                        result_node = ast.Str(s=result)
                    else:
                        return node
                    
                    # Check if folding would reduce size
                    unparsed_result = unparse_expression(result_node)
                    if len(unparsed_result) < len(unparsed_op):
                        return result_node
                except:
                    pass
        
        return node

    def visit_BinOp(self, node):
        """Visit a binary operation and fold if possible"""
        # First visit children to fold nested constants
        self.visit(node.left)
        self.visit(node.right)
        
        # Then try to fold this operation
        return self.fold(node)

    def visit_UnaryOp(self, node):
        """Visit a unary operation and fold if possible"""
        # First visit child to fold nested constants
        self.visit(node.operand)
        
        # Then try to fold this operation
        return self.fold(node)


def equal_value_and_type(a, b):
    if type(a) != type(b):
        return False

    if isinstance(a, float) and math.isnan(a) and not math.isnan(b):
        return False

    return a == b


def safe_eval(expression):
    empty_globals = {}
    empty_locals = {}

    # This will return the value, or could raise an exception
    return eval(expression, empty_globals, empty_locals)


def unparse_expression(node):
    expression_printer = ExpressionPrinter()
    return expression_printer(node)
