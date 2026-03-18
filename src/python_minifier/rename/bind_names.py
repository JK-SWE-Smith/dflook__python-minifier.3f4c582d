import python_minifier.ast_compat as ast

from python_minifier.rename.binding import NameBinding
from python_minifier.rename.util import arg_rename_in_place, builtins, get_global_namespace
from python_minifier.transforms.suite_transformer import NodeVisitor


import python_minifier.ast_compat as ast

from python_minifier.rename.binding import NameBinding
from python_minifier.rename.util import arg_rename_in_place, builtins, get_global_namespace
from python_minifier.transforms.suite_transformer import NodeVisitor


class NameBinder(NodeVisitor):
    """
    Create a NameBinding for each name that is bound

    The NameBinding is added to the bindings dictionary in the namespace node the name is local to.
    """

    def __call__(self, module):
        """TODO: Implement this function"""
        pass

    def get_binding(self, name, namespace):
        """TODO: Implement this function"""
        pass

    def visit_Name(self, node):
        """TODO: Implement this function"""
        pass

    def visit_ClassDef(self, node):
        """TODO: Implement this function"""
        pass

    def visit_FunctionDef(self, node):
        """TODO: Implement this function"""
        pass

    def visit_AsyncFunctionDef(self, node):
        """TODO: Implement this function"""
        pass

    def visit_alias(self, node):
        """TODO: Implement this function"""
        pass

    def visit_arguments(self, node):
        """TODO: Implement this function"""
        pass

    def visit_arg(self, node):
        """TODO: Implement this function"""
        pass

    def visit_ExceptHandler(self, node):
        """TODO: Implement this function"""
        pass

    def visit_Global(self, node):
        """TODO: Implement this function"""
        pass

    def visit_MatchAs(self, node):
        """TODO: Implement this function"""
        pass

    def visit_MatchStar(self, node):
        """TODO: Implement this function"""
        pass

    def visit_MatchMapping(self, node):
        """TODO: Implement this function"""
        pass

    def visit_TypeVar(self, node):
        """TODO: Implement this function"""
        pass

    def visit_TypeVarTuple(self, node):
        """TODO: Implement this function"""
        pass

    def visit_ParamSpec(self, node):
        """TODO: Implement this function"""
        pass


def bind_names(module):
    """
    Bind names to their local namespace

    :param module: The module to bind names in
    :type: :class:`ast.Module`

    """

    NameBinder()(module)


def bind_names(module):
    """
    Bind names to their local namespace

    :param module: The module to bind names in
    :type: :class:`ast.Module`

    """

    NameBinder()(module)
