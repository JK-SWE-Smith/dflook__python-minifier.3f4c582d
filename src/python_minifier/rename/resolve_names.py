import python_minifier.ast_compat as ast

from python_minifier.rename.binding import BuiltinBinding, NameBinding
from python_minifier.rename.util import builtins, get_global_namespace, get_nonlocal_namespace


def get_binding(name, namespace):
    if name in namespace.global_names and not isinstance(namespace, ast.Module):
        return get_binding(name, get_global_namespace(namespace))
    elif name in namespace.nonlocal_names and not isinstance(namespace, ast.Module):
        return get_binding(name, get_nonlocal_namespace(namespace))

    for binding in namespace.bindings:
        if binding.name == name:
            return binding

    if not isinstance(namespace, ast.Module):
        return get_binding(name, get_nonlocal_namespace(namespace))

    else:
        # This is unresolved at global scope - is it a builtin?
        if name in dir(builtins):
            if name in ['exec', 'eval', 'locals', 'globals', 'vars']:
                namespace.tainted = True

            binding = BuiltinBinding(name, namespace)
            namespace.bindings.append(binding)
            return binding

        else:
            binding = NameBinding(name)
            binding.disallow_rename()
            namespace.bindings.append(binding)
            return binding


def get_binding_disallow_class_namespace_rename(name, namespace):
    binding = get_binding(name, namespace)

    if isinstance(namespace, ast.ClassDef):
        # This name will become an attribute of a class, so it can't be renamed
        binding.disallow_rename()

    return binding


def resolve_names(node):
    """
    Resolve unbound names to a NameBinding

    :param node: The module to resolve names in
    :type node: :class:`ast.Module`

    """
    if isinstance(node, ast.Module):
        # Initialize the module's namespace
        node.namespace = type('Namespace', (), {
            'bindings': [],
            'global_names': set(node.globals) if hasattr(node, 'globals') and node.globals else set(),
            'nonlocal_names': set(),
            'tainted': False,
        })()
        
        for child in node.body:
            resolve_names(child)
    
    elif isinstance(node, ast.FunctionDef):
        # Create namespace for function
        node.namespace = type('Namespace', (), {
            'bindings': [],
            'global_names': set(node.globals) if hasattr(node, 'globals') and node.globals else set(),
            'nonlocal_names': set(),
            'tainted': False,
        })()
        
        # Process default arguments (they're in the enclosing scope)
        for default in node.args.defaults:
            resolve_names(default)
        for default in node.args.kw_defaults:
            if default is not None:
                resolve_names(default)
        
        for child in node.body:
            resolve_names(child)
    
    elif isinstance(node, ast.AsyncFunctionDef):
        # Same as FunctionDef
        node.namespace = type('Namespace', (), {
            'bindings': [],
            'global_names': set(node.globals) if hasattr(node, 'globals') and node.globals else set(),
            'nonlocal_names': set(),
            'tainted': False,
        })()
        
        for default in node.args.defaults:
            resolve_names(default)
        for default in node.args.kw_defaults:
            if default is not None:
                resolve_names(default)
        
        for child in node.body:
            resolve_names(child)
    
    elif isinstance(node, ast.ClassDef):
        # Create namespace for class
        node.namespace = type('Namespace', (), {
            'bindings': [],
            'global_names': set(),
            'nonlocal_names': set(),
            'tainted': False,
        })()
        
        # Class bases are evaluated in the enclosing scope
        for base in node.bases:
            resolve_names(base)
        # Class keyword arguments are evaluated in the enclosing scope
        for keyword in node.keywords:
            resolve_names(keyword)
        
        for child in node.body:
            resolve_names(child)
    
    elif isinstance(node, ast.Name):
        # This is a name reference - resolve it to a binding
        if isinstance(node.ctx, ast.Load):
            # Looking up a name
            # Walk up to find the nearest namespace
            current = node
            namespace = None
            while hasattr(current, 'parent'):
                current = current.parent
                if hasattr(current, 'namespace'):
                    namespace = current.namespace
                    break
            
            if namespace is not None:
                node.binding = get_binding_disallow_class_namespace_rename(node.id, namespace)
            else:
                # Fallback to module namespace if no other namespace found
                current = node
                while hasattr(current, 'parent'):
                    current = current.parent
                if hasattr(current, 'namespace'):
                    node.binding = get_binding_disallow_class_namespace_rename(node.id, current.namespace)
                    
        elif isinstance(node.ctx, ast.Store):
            # Assigning to a name - create or update binding
            current = node
            namespace = None
            while hasattr(current, 'parent'):
                current = current.parent
                if hasattr(current, 'namespace'):
                    namespace = current.namespace
                    break
            
            if namespace is not None:
                # Check if this is a global or nonlocal declaration
                if hasattr(node, 'parent') and isinstance(node.parent, ast.Global):
                    namespace.global_names.add(node.id)
                elif hasattr(node, 'parent') and isinstance(node.parent, ast.Nonlocal):
                    namespace.nonlocal_names.add(node.id)
                
                # Check if binding already exists
                existing_binding = None
                for binding in namespace.bindings:
                    if binding.name == node.id:
                        existing_binding = binding
                        break
                
                if existing_binding is None:
                    node.binding = NameBinding(node.id)
                    namespace.bindings.append(node.binding)
                else:
                    node.binding = existing_binding
                    
        elif isinstance(node.ctx, ast.Del):
            # Deleting a name - mark it as deleted or remove binding
            current = node
            namespace = None
            while hasattr(current, 'parent'):
                current = current.parent
                if hasattr(current, 'namespace'):
                    namespace = current.namespace
                    break
            
            if namespace is not None:
                for binding in namespace.bindings:
                    if binding.name == node.id:
                        binding.mark_deleted()
                        break
    
    elif isinstance(node, ast.Global):
        # Handle global declarations
        pass
    
    elif isinstance(node, ast.Nonlocal):
        # Handle nonlocal declarations
        pass
    
    else:
        # Recursively process child nodes
        for child in ast.iter_child_nodes(node):
            if hasattr(node, 'parent'):
                child.parent = node
            else:
                child.parent = node
            resolve_names(child)
