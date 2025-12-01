"""
Utility functions for code analysis and validation
"""
import os
import ast
import re
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class CodeValidator:
    """Validates and preprocesses code for analysis"""
    
    @staticmethod
    def validate_python_syntax(code: str) -> Tuple[bool, Optional[str]]:
        """
        Validate Python code syntax
        
        Args:
            code: Python code string
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            ast.parse(code)
            return True, None
        except SyntaxError as e:
            error_msg = f"Syntax error at line {e.lineno}: {e.msg}"
            return False, error_msg
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def check_code_length(code: str, max_length: Optional[int] = None) -> Tuple[bool, int]:
        """
        Check if code length is within acceptable limits
        
        Args:
            code: Code string
            max_length: Maximum allowed length (defaults to env var MAX_CODE_LENGTH)
            
        Returns:
            Tuple of (is_valid, actual_length)
        """
        if max_length is None:
            max_length = int(os.getenv("MAX_CODE_LENGTH", "10000"))
        
        code_length = len(code)
        return code_length <= max_length, code_length
    
    @staticmethod
    def sanitize_code(code: str) -> str:
        """
        Sanitize code by removing potentially harmful patterns
        
        Args:
            code: Raw code string
            
        Returns:
            Sanitized code string
        """
        # Remove any potential script injection attempts
        # This is a basic sanitization - extend as needed
        sanitized = code.strip()
        return sanitized
    
    @staticmethod
    def extract_functions(code: str) -> List[Dict[str, any]]:
        """
        Extract function definitions from Python code
        
        Args:
            code: Python code string
            
        Returns:
            List of dicts containing function info (name, line_start, line_end)
        """
        try:
            tree = ast.parse(code)
            functions = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        "name": node.name,
                        "line_start": node.lineno,
                        "line_end": node.end_lineno,
                        "args": [arg.arg for arg in node.args.args],
                        "has_docstring": ast.get_docstring(node) is not None
                    })
            
            return functions
        except Exception as e:
            logger.error(f"Error extracting functions: {str(e)}")
            return []
    
    @staticmethod
    def extract_classes(code: str) -> List[Dict[str, any]]:
        """
        Extract class definitions from Python code
        
        Args:
            code: Python code string
            
        Returns:
            List of dicts containing class info
        """
        try:
            tree = ast.parse(code)
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    methods = [
                        n.name for n in node.body 
                        if isinstance(n, ast.FunctionDef)
                    ]
                    
                    classes.append({
                        "name": node.name,
                        "line_start": node.lineno,
                        "line_end": node.end_lineno,
                        "methods": methods,
                        "has_docstring": ast.get_docstring(node) is not None
                    })
            
            return classes
        except Exception as e:
            logger.error(f"Error extracting classes: {str(e)}")
            return []
    
    @staticmethod
    def count_lines_of_code(code: str) -> Dict[str, int]:
        """
        Count different types of lines in code
        
        Args:
            code: Code string
            
        Returns:
            Dict with total, code, comment, and blank line counts
        """
        lines = code.split('\n')
        total = len(lines)
        blank = sum(1 for line in lines if not line.strip())
        comments = sum(1 for line in lines if line.strip().startswith('#'))
        code_lines = total - blank - comments
        
        return {
            "total": total,
            "code": code_lines,
            "comments": comments,
            "blank": blank
        }


class CodeFormatter:
    """Formats code and review results for display"""
    
    @staticmethod
    def format_review_response(response: Dict) -> str:
        """
        Format LLM response for better readability
        
        Args:
            response: Response dict from LLM handler
            
        Returns:
            Formatted string
        """
        content = response.get("content", "")
        usage = response.get("usage", {})
        
        formatted = f"{content}\n\n"
        formatted += "---\n"
        formatted += f"Tokens used: {usage.get('total_tokens', 0)} "
        formatted += f"(prompt: {usage.get('prompt_tokens', 0)}, "
        formatted += f"completion: {usage.get('completion_tokens', 0)})\n"
        
        return formatted
    
    @staticmethod
    def extract_code_blocks(text: str) -> List[str]:
        """
        Extract code blocks from markdown-formatted text
        
        Args:
            text: Text containing code blocks
            
        Returns:
            List of code block contents
        """
        pattern = r"```(?:\w+)?\n(.*?)```"
        matches = re.findall(pattern, text, re.DOTALL)
        return matches
    
    @staticmethod
    def highlight_code_issues(code: str, issues: List[Dict]) -> str:
        """
        Add inline comments to code highlighting issues
        
        Args:
            code: Original code
            issues: List of issue dicts with 'line' and 'message' keys
            
        Returns:
            Code with inline issue markers
        """
        lines = code.split('\n')
        
        for issue in sorted(issues, key=lambda x: x.get('line', 0), reverse=True):
            line_num = issue.get('line', 0)
            if 0 < line_num <= len(lines):
                message = issue.get('message', 'Issue detected')
                lines[line_num - 1] += f"  # ⚠️ {message}"
        
        return '\n'.join(lines)


def estimate_tokens(text: str) -> int:
    """
    Rough estimation of token count
    More accurate with tiktoken, but this works without it
    
    Args:
        text: Text to estimate tokens for
        
    Returns:
        Estimated token count
    """
    # Rough approximation: 1 token ≈ 4 characters for English text
    return len(text) // 4


def truncate_code_for_context(code: str, max_tokens: int = 3000) -> str:
    """
    Truncate code if it exceeds token limit
    
    Args:
        code: Code to potentially truncate
        max_tokens: Maximum tokens allowed
        
    Returns:
        Original or truncated code with notice
    """
    estimated_tokens = estimate_tokens(code)
    
    if estimated_tokens <= max_tokens:
        return code
    
    # Calculate how much to keep
    chars_to_keep = max_tokens * 4
    truncated = code[:chars_to_keep]
    
    return f"{truncated}\n\n# ... (code truncated due to length)"


def get_file_info(code: str, language: str = "python") -> Dict:
    """
    Get comprehensive information about code file
    
    Args:
        code: Code string
        language: Programming language
        
    Returns:
        Dict with various code metrics
    """
    validator = CodeValidator()
    
    info = {
        "language": language,
        "line_counts": validator.count_lines_of_code(code),
        "estimated_tokens": estimate_tokens(code),
        "functions": validator.extract_functions(code) if language == "python" else [],
        "classes": validator.extract_classes(code) if language == "python" else [],
    }
    
    if language == "python":
        is_valid, error = validator.validate_python_syntax(code)
        info["syntax_valid"] = is_valid
        info["syntax_error"] = error
    
    return info