import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer


import python_minifier.ast_compat as ast

from python_minifier.transforms.suite_transformer import SuiteTransformer


class CombineImports(SuiteTransformer):
    """
    Combine multiple import statements where possible

    This doesn't change the order of imports

    """

    def _combine_import(self, node_list, parent):
        """Combine multiple import statements (import a, import b -> import a, b)"""
        # Group imports by module
        imports_by_module = {}
        
        for node in node_list:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module_name = alias.name
                    if module_name not in imports_by_module:
                        imports_by_module[module_name] = []
                    imports_by_module[module_name].append(node)
        
        # Combine imports from the same module
        result = []
        for module_name, import_nodes in imports_by_module.items():
            if len(import_nodes) > 1:
                # Combine multiple imports from the same module
                combined_names = []
                for node in import_nodes:
                    combined_names.extend(node.names)
                result.append(ast.Import(names=combined_names))
            else:
                result.append(import_nodes[0])
        
        return result

    def _combine_import_from(self, node_list, parent):
        """Combine multiple from...import statements (from a import b, from a import c -> from a import b, c)"""
        # Group from-imports by module
        imports_from_by_module = {}
        
        for node in node_list:
            if isinstance(node, ast.ImportFrom):
                module_name = node.module
                if module_name not in imports_from_by_module:
                    imports_from_by_module[module_name] = []
                imports_from_by_module[module_name].append(node)
        
        # Combine from-imports from the same module
        result = []
        for module_name, import_nodes in imports_from_by_module.items():
            if len(import_nodes) > 1:
                # Combine multiple from-imports from the same module
                combined_names = []
                for node in import_nodes:
                    combined_names.extend(node.names)
                result.append(ast.ImportFrom(module=module_name, names=combined_names, level=node.level))
            else:
                result.append(import_nodes[0])
        
        return result

    def suite(self, node_list, parent):
        """Combine multiple import statements where possible"""
        # Separate import statements from other statements
        import_nodes = []
        other_nodes = []
        
        for node in node_list:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                import_nodes.append(node)
            else:
                other_nodes.append(node)
        
        # Combine regular imports
        combined_regular_imports = self._combine_import(import_nodes, parent)
        
        # Combine from-imports
        combined_from_imports = self._combine_import_from(import_nodes, parent)
        
        # Return combined imports followed by other statements
        return combined_regular_imports + combined_from_imports + other_nodes
