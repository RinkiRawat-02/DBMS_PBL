class ASTNode:
    def to_dict(self):
        result = {'type': self.__class__.__name__}
        for key, value in self.__dict__.items():
            if isinstance(value, list):
                result[key] = [item.to_dict() if isinstance(item, ASTNode) else item for item in value]
            elif isinstance(value, ASTNode):
                result[key] = value.to_dict()
            else:
                result[key] = value
        return result

class SelectNode(ASTNode):
    def __init__(self, columns, tables, where=None, joins=None, distinct=False, groupby=None, orderby=None):
        self.columns = columns
        self.tables = tables
        self.where = where
        self.joins = joins or []
        self.distinct = distinct
        self.groupby = groupby
        self.orderby = orderby

class GroupByNode(ASTNode):
    def __init__(self, group_columns, having=None):
        self.group_columns = group_columns
        self.having = having

class AggregateNode(ASTNode):
    def __init__(self, func, expr, alias=None):
        self.func = func.upper()
        self.expr = expr
        self.alias = alias

class OrderByNode(ASTNode):
    def __init__(self, items):
        self.items = items  # [(expr, direction, nulls)]

class SetOperationNode(ASTNode):
    def __init__(self, op, left, right, all_flag=False):
        self.op = op
        self.left = left
        self.right = right
        self.all_flag = all_flag

class InsertNode(ASTNode):
    def __init__(self, table, columns, values_or_select):
        self.table = table
        self.columns = columns
        self.values_or_select = values_or_select

class UpdateNode(ASTNode):
    def __init__(self, table, assignments, where=None):
        self.table = table
        self.assignments = assignments
        self.where = where

class DeleteNode(ASTNode):
    def __init__(self, table, where=None):
        self.table = table
        self.where = where

class CreateTableNode(ASTNode):
    def __init__(self, table, columns_def):
        self.table = table
        self.columns_def = columns_def

class ColumnNode(ASTNode):
    def __init__(self, name, table=None, alias=None, is_aggregate=False):
        self.name = name
        self.table = table
        self.alias = alias
        self.is_aggregate = is_aggregate

class TableNode(ASTNode):
    def __init__(self, name, alias=None):
        self.name = name
        self.alias = alias

class JoinNode(ASTNode):
    def __init__(self, join_type, table, condition):
        self.join_type = join_type
        self.table = table
        self.condition = condition

class ComparisonNode(ASTNode):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

class LogicalNode(ASTNode):
    def __init__(self, operator, operands):
        self.operator = operator
        self.operands = operands

class IdentifierNode(ASTNode):
    def __init__(self, name, table=None):
        self.name = name
        self.table = table

class LiteralNode(ASTNode):
    def __init__(self, value, literal_type):
        self.value = value
        self.literal_type = literal_type

class ArithmeticNode(ASTNode):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right