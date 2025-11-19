from backend.ast.nodes import *
from backend.core.exceptions import ASTException

class ASTBuilder:
    def build(self, parse_tree):
        if not parse_tree:
            raise ASTException("No parse tree")
        # Map parse to AST (simplified for SELECT)
        if isinstance(parse_tree, SelectNode):
            return parse_tree
        raise ASTException("Invalid parse tree")