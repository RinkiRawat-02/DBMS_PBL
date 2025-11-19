from flask import Blueprint, request, jsonify
from backend.compiler.tokenizer import Tokenizer
from backend.compiler.parser import Parser
from backend.compiler.ast_builder import ASTBuilder
from backend.compiler.analyzer import SemanticAnalyzer
from backend.compiler.converter import RAConverter
from backend.core.utils import tree_to_dict

api_bp = Blueprint('api', __name__)

@api_bp.route('/process', methods=['POST'])
def process_query():
    data = request.json
    query = data.get('query', '').strip()
    if not query:
        return jsonify({'error': 'No query provided'}), 400
    
    try:
        tokens = Tokenizer(query).tokenize()
        parse_tree = Parser(tokens).parse()
        ast = ASTBuilder().build(parse_tree)
        semantic = SemanticAnalyzer().analyze(ast)
        if not semantic['valid']:
            return jsonify({'stages': {'semantic': semantic}, 'error': 'Semantic errors'})
        ra = RAConverter().convert(ast)
        
        stages = {
            'tokenization': {'tokens': [t.to_dict() for t in tokens]},
            'parsing': tree_to_dict(parse_tree),
            'ast': ast.to_dict(),
            'semantic': semantic,
            'relational_algebra': ra
        }
        return jsonify({'stages': stages})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/schema')
def get_schema():
    from backend.config import Config
    return jsonify({'schema': Config.SAMPLE_SCHEMA})

@api_bp.route('/health')
def health():
    return jsonify({'status': 'healthy'})