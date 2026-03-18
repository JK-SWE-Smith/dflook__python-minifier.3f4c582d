import python_minifier.ast_compat as ast


class CompareError(RuntimeError):
    """
    Raised when an AST compares unequal.
    """

    def __init__(self, lnode, rnode, msg=None):
        self.lnode = lnode
        self.rnode = rnode
        self.msg = msg

    def __repr__(self):
        return 'NodeError(%r, %r)' % (self.lnode, self.rnode)

    def namespace(self, node):
        if hasattr(node, 'namespace'):
            if isinstance(node.namespace, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                return self.namespace(node.namespace) + '.' + node.namespace.name
            elif isinstance(node.namespace, ast.Module):
                return ''
            else:
                return repr(node.namespace.__class__)

        return None

    def __str__(self):
        error = ''

        if self.msg:
            error += self.msg

        if self.namespace(self.lnode):
            error += ' in namespace ' + self.namespace(self.lnode)

        if self.lnode and hasattr(self.lnode, 'lineno'):
            error += ' at source %i:%i' % (self.lnode.lineno, self.lnode.col_offset)

        return error


def compare_ast(l_ast, r_ast):
    """
    Compare Python Abstract Syntax Trees

    >>> compare_ast(l_ast, r_ast)

    If the AST's are not identical, an exception will be raised.

    """
    def _compare_nodes(l_node, r_node, path=""):
        # Compare node types
        if type(l_node) is not type(r_node):
            raise CompareError(
                l_node, r_node,
                "Node type mismatch: {} != {} at {}".format(
                    type(l_node).__name__, type(r_node).__name__, path
                )
            )
        
        # If not an AST node (e.g., None, string, number), compare directly
        if not isinstance(l_node, ast.AST):
            if l_node != r_node:
                raise CompareError(l_node, r_node, "Value mismatch at " + path)
            return
        
        # Get all attributes from the AST node
        for attr in ast.iter_fields(l_node):
            if attr[0].startswith('_'):
                continue
            
            l_val = attr[1]
            r_val = r_node.__dict__.get(attr[0], None)
            
            # Recursively compare AST nodes
            if isinstance(l_val, ast.AST):
                _compare_nodes(l_val, r_val, path + '.' + attr[0])
            # Compare lists of AST nodes
            elif isinstance(l_val, list):
                if len(l_val) != len(r_val):
                    raise CompareError(
                        l_node, r_node,
                        "List length mismatch for {}: {} != {} at {}".format(
                            attr[0], len(l_val), len(r_val), path
                        )
                    )
                for i, (l_item, r_item) in enumerate(zip(l_val, r_val)):
                    if isinstance(l_item, ast.AST):
                        _compare_nodes(l_item, r_item, path + '.' + attr[0] + '[' + str(i) + ']')
                    else:
                        if l_item != r_item:
                            raise CompareError(
                                l_node, r_node,
                                "Value mismatch in list at " + path + '.' + attr[0] + '[' + str(i) + ']'
                            )
            # Compare other values directly
            else:
                if l_val != r_val:
                    raise CompareError(
                        l_node, r_node,
                        "Value mismatch for {}: {} != {} at {}".format(
                            attr[0], l_val, r_val, path
                        )
                    )
    
    _compare_nodes(l_ast, r_ast)
