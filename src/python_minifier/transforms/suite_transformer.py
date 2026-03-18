import python_minifier.ast_compat as ast
from python_minifier.ast_annotation import get_parent, add_parent as add_node_parent

from python_minifier.rename.mapper import add_parent


class NodeVisitor(object):
    def visit(self, node):
        """Visit a node."""
        method = 'visit_' + node.__class__.__name__
        visitor = getattr(self, method, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        """Called if no explicit visitor function exists for a node."""
        for _field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        self.visit(item)
            elif isinstance(value, ast.AST):
                self.visit(value)

    def visit_Constant(self, node):
        if node.value in [None, True, False]:
            method = 'visit_NameConstant'
        elif isinstance(node.value, (int, float, complex)):
            method = 'visit_Num'
        elif isinstance(node.value, str):
            method = 'visit_Str'
        elif isinstance(node.value, bytes):
            method = 'visit_Bytes'
        elif node.value == Ellipsis:
            method = 'visit_Ellipsis'
        else:
            raise RuntimeError('Unknown Constant value %r' % type(node.value))

        visitor = getattr(self, method, self.generic_visit)
        return visitor(node)


class SuiteTransformer(NodeVisitor):
    """
    Transform suites of instructions
    """

    def __call__(self, node):
        """Visit a node."""
        return self.visit(node)

    def visit_ClassDef(self, node):
        """Visit a ClassDef node."""
        add_parent(node)
        self.suite(node.body, node)
        for base in node.bases:
            self.visit(base)
        for keyword in node.keywords:
            self.visit(keyword)
        if node.decorator_list:
            for decorator in node.decorator_list:
                self.visit(decorator)

    def visit_FunctionDef(self, node):
        """Visit a FunctionDef node."""
        add_parent(node)
        self.suite(node.args.args, node)
        self.suite(node.body, node)
        for decorator in node.decorator_list:
            self.visit(decorator)

    def visit_AsyncFunctionDef(self, node):
        """Visit an AsyncFunctionDef node."""
        add_parent(node)
        self.suite(node.args.args, node)
        self.suite(node.body, node)
        for decorator in node.decorator_list:
            self.visit(decorator)

    def visit_For(self, node):
        """Visit a For node."""
        add_parent(node)
        self.visit(node.target)
        self.visit(node.iter)
        self.suite(node.body, node)
        if node.orelse:
            self.suite(node.orelse, node)

    def visit_AsyncFor(self, node):
        """Visit an AsyncFor node."""
        add_parent(node)
        self.visit(node.target)
        self.visit(node.iter)
        self.suite(node.body, node)
        if node.orelse:
            self.suite(node.orelse, node)

    def visit_If(self, node):
        """Visit an If node."""
        add_parent(node)
        self.visit(node.test)
        self.suite(node.body, node)
        if node.orelse:
            self.suite(node.orelse, node)

    def visit_Try(self, node):
        """Visit a Try node."""
        add_parent(node)
        self.suite(node.body, node)
        for handler in node.handlers:
            self.visit(handler)
        if node.orelse:
            self.suite(node.orelse, node)
        if node.finalbody:
            self.suite(node.finalbody, node)

    def visit_While(self, node):
        """Visit a While node."""
        add_parent(node)
        self.visit(node.test)
        self.suite(node.body, node)
        if node.orelse:
            self.suite(node.orelse, node)

    def visit_With(self, node):
        """Visit a With node."""
        add_parent(node)
        for item in node.items:
            self.visit(item)
        self.suite(node.body, node)

    def visit_AsyncWith(self, node):
        """Visit an AsyncWith node."""
        add_parent(node)
        for item in node.items:
            self.visit(item)
        self.suite(node.body, node)

    def visit_Module(self, node):
        """Visit a Module node."""
        add_parent(node)
        self.suite(node.body, node)

    def suite(self, node_list, parent):
        """Visit a suite of instructions."""
        for node in node_list:
            self.add_child(node, parent)

    def generic_visit(self, node):
        """Called if no explicit visitor function exists for a node."""
        add_parent(node)
        for _field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        self.visit(item)
            elif isinstance(value, ast.AST):
                self.visit(value)

    def add_child(self, child, parent, namespace=None):
        """Add a child node to a parent."""
        add_parent(child)
        self.visit(child)
