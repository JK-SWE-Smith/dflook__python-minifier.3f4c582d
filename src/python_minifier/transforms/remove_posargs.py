import python_minifier.ast_compat as ast


def remove_posargs(node):

    for child in ast.iter_child_nodes(node):
        remove_posargs(child)

    return node
