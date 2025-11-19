class SQLtoRAException(Exception):
    pass

class TokenizerException(SQLtoRAException):
    pass

class ParserException(SQLtoRAException):
    pass

class ASTException(SQLtoRAException):
    pass

class SemanticException(SQLtoRAException):
    pass

class RAConversionException(SQLtoRAException):
    pass