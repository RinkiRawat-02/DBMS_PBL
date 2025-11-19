from backend.ast.nodes import *
from backend.core.exceptions import RAConversionException

class RAConverter:
    def convert(self, ast_node):
        if isinstance(ast_node, SelectNode):
            return self.convert_select(ast_node)
        elif isinstance(ast_node, SetOperationNode):
            return self.convert_set_operation(ast_node)
        raise RAConversionException(f"Unsupported node: {type(ast_node)}")

    def convert_select(self, node: SelectNode):
        expr = "employees"  # Base
        if node.where:
            cond = self.convert_condition(node.where)
            expr = f"σ_{{{cond}}}({expr})"
        if node.groupby:
            group_list = ", ".join(c.name for c in node.groupby.group_columns)
            agg_list = "; ".join(f"{c.alias or c.func} ← {c.func}({c.expr.name})" for c in node.columns if isinstance(c, AggregateNode))
            expr = f"γ_{{{group_list}; {agg_list}}}({expr})"
            if node.groupby.having:
                having = self.convert_condition(node.groupby.having)
                expr = f"σ_{{{having}}}({expr})"
        proj = ", ".join(c.alias or c.name for c in node.columns)
        expr = f"π_{{{proj}}}({expr})"
        if node.orderby:
            sort_list = ", ".join(f"{i[0].name} {i[1]}" for i in node.orderby.items)
            expr = f"τ_{{{sort_list}}}({expr})"
        if node.distinct:
            expr = f"δ({expr})"
        tree = self.build_ra_tree(node)
        return {
            'expression': expr,
            'tree': tree,
            'description': f"From {', '.join(t.name for t in node.tables)} → {proj}"
        }

    def convert_set_operation(self, node: SetOperationNode):
        left = self.convert(node.left)['expression']
        right = self.convert(node.right)['expression']
        op = '∪' if node.op == 'UNION' else '∩' if node.op == 'INTERSECT' else '−'
        if node.all_flag:
            op += '⁺'
        return f"({left}) {op} ({right})"

    def convert_condition(self, cond):
        if isinstance(cond, ComparisonNode):
            left = self.convert_expr(cond.left)
            right = self.convert_expr(cond.right)
            return f"{left} {cond.operator} {right}"
        return "condition"

    def convert_expr(self, expr):
        if isinstance(expr, IdentifierNode):
            return f"{expr.table}.{expr.name}" if expr.table else expr.name
        elif isinstance(expr, LiteralNode):
            return str(expr.value)
        return "expr"

    def build_ra_tree(self, node):
        ops = []
        if node.groupby:
            ops.append({'symbol': 'γ', 'operation': 'Group & Aggregate', 'details': ', '.join(c.name for c in node.groupby.group_columns)})
        if node.orderby:
            ops.append({'symbol': 'τ', 'operation': 'Sort', 'details': ', '.join(f"{i[0].name} {i[1]}" for i in node.orderby.items)})
        return ops