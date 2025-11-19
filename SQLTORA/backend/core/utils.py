import logging
from backend.config import Config

def setup_logger(name):
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, Config.LOG_LEVEL))
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(Config.LOG_FORMAT))
        logger.addHandler(handler)
    return logger

def tree_to_dict(node):
    if node is None:
        return None
    result = {'type': node.__class__.__name__ if hasattr(node, '__class__') else getattr(node, 'type', 'Unknown')}
    if hasattr(node, 'value'):
        result['value'] = node.value
    if hasattr(node, 'children'):
        result['children'] = [tree_to_dict(child) for child in node.children]
    for key, value in node.__dict__.items():
        if key not in ['type', 'value', 'children'] and not key.startswith('_'):
            if isinstance(value, (list, tuple)):
                result[key] = [tree_to_dict(v) if hasattr(v, 'to_dict') else v for v in value]
            elif hasattr(value, 'to_dict'):
                result[key] = value.to_dict()
            else:
                result[key] = value
    return result