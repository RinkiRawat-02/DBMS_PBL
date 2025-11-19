from backend.ast.nodes import *
from backend.config import Config
from backend.core.exceptions import SemanticException

class SemanticAnalyzer:
    def __init__(self):
        self.schema = Config.SAMPLE_SCHEMA
        self.table_aliases = {}
        self.errors = []
        self.warnings = []

    def analyze(self, ast_node):
        self.errors = []
        self.warnings = []
        self.table_aliases = {}
        
        if isinstance(ast_node, SelectNode):
            self.analyze_select(ast_node)
        
        return {
            'valid': len(self.errors) == 0,
            'errors': self.errors,
            'warnings': self.warnings
        }

    def analyze_select(self, node: SelectNode):
        for table in node.tables:
            self.table_aliases[table.alias or table.name] = table.name
        for col in node.columns:
            self.validate_column(col)
        if node.groupby:
            grouped = {c.name for c in node.groupby.group_columns}
            for col in node.columns:
                if not col.is_aggregate and col.name not in grouped:
                    self.errors.append(f"Column '{col.name}' must be in GROUP BY or aggregated")
        if node.where:
            self.validate_no_aggregates(node.where)

    def validate_column(self, col):
        if col.name == '*':
            return
        actual_table = self.table_aliases.get(col.table, col.table)
        if actual_table in self.schema and col.name in self.schema[actual_table]:
            return
        self.errors.append(f"Column '{col.name}' not found in table '{actual_table}'")

    def validate_no_aggregates(self, node):
        if isinstance(node, AggregateNode):
            self.errors.append("Aggregates not allowed in WHERE (use HAVING)")