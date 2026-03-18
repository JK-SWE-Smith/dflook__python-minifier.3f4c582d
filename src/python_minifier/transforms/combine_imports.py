import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer


class CombineImports(SuiteTransformer):
    """
    Combine multiple import statements where possible

    This doesn't change the order of imports

    """

    def _combine_import(self, node_list, parent):

        alias = []
        namespace = None

        for statement in node_list:
            namespace = statement.namespace
            if isinstance(statement, ast.Import):
                alias += statement.names
            else:
                if alias:
                    yield self.add_child(ast.Import(names=alias), parent=parent, namespace=namespace)
                    alias = []

                yield statement

        if alias:
            yield self.add_child(ast.Import(names=alias), parent=parent, namespace=namespace)

    def _combine_import_from(self, node_list, parent):

        prev_import = None
        alias = []

        def combine(statement):
            if not isinstance(statement, ast.ImportFrom):
                return False

            if len(statement.names) == 1 and statement.names[0].name == '*':
                return False

            if prev_import is None:
                return True

            if statement.module == prev_import.module and statement.level == prev_import.level:
                return True

            return False

        for statement in node_list:
            if combine(statement):
                prev_import = statement
                alias += statement.names
            else:
                if alias:
                    yield self.add_child(
                        ast.ImportFrom(module=prev_import.module, names=alias, level=prev_import.level), parent=parent, namespace=prev_import.namespace
                    )
                    alias = []

                yield statement

        if alias:
            yield self.add_child(
                ast.ImportFrom(module=prev_import.module, names=alias, level=prev_import.level), parent=parent, namespace=prev_import.namespace
            )

    def suite(self, node_list, parent):
        """TODO: Implement this function"""
        # Group consecutive import statements
        import_group = []
    
        for statement in node_list:
            if isinstance(statement, (ast.Import, ast.ImportFrom)):
                # Add to import group
                import_group.append(statement)
            else:
                # When we hit a non-import statement, process the accumulated imports
                if import_group:
                    # Combine Import statements
                    for combined in self._combine_import(import_group, parent):
                        yield combined
                    # Combine ImportFrom statements
                    for combined in self._combine_import_from(import_group, parent):
                        yield combined
                    import_group = []
            
                # Yield the non-import statement as-is
                yield statement
    
        # Handle any remaining import statements at the end
        if import_group:
            for combined in self._combine_import(import_group, parent):
                yield combined
            for combined in self._combine_import_from(import_group, parent):
                yield combined
