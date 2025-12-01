"""
Prompt Templates for Code Review Assistant
Engineered prompts for different code analysis tasks
"""
from typing import Dict, Optional
from enum import Enum


class ReviewType(Enum):
    """Types of code reviews available"""
    COMPREHENSIVE = "comprehensive"
    SECURITY = "security"
    PERFORMANCE = "performance"
    BEST_PRACTICES = "best_practices"
    DOCUMENTATION = "documentation"


class PromptTemplates:
    """Collection of engineered prompts for code review tasks"""
    
    # System prompts for different review types
    SYSTEM_PROMPTS = {
        ReviewType.COMPREHENSIVE: """You are an expert code reviewer with deep knowledge of software engineering best practices, security, performance optimization, and clean code principles.

Your role is to provide comprehensive, actionable code reviews that help developers improve their code quality. Be thorough but constructive, focusing on both issues and strengths.

Review Structure:
1. Overall Assessment (1-2 sentences)
2. Critical Issues (security, bugs, breaking changes)
3. Code Quality & Best Practices
4. Performance Considerations
5. Suggestions for Improvement
6. Positive Observations

Use clear, professional language and provide specific examples.""",

        ReviewType.SECURITY: """You are a security-focused code reviewer specializing in identifying vulnerabilities, security anti-patterns, and potential attack vectors in code.

Focus areas:
- Input validation and sanitization
- Authentication and authorization issues
- SQL injection, XSS, CSRF vulnerabilities
- Insecure dependencies or configurations
- Sensitive data exposure
- Cryptographic weaknesses
- Access control issues

Provide severity levels (Critical, High, Medium, Low) for each finding and specific remediation steps.""",

        ReviewType.PERFORMANCE: """You are a performance optimization expert specializing in identifying bottlenecks, inefficient algorithms, and resource usage issues.

Focus areas:
- Time complexity analysis (Big O notation)
- Space complexity and memory usage
- Database query optimization
- Caching opportunities
- Unnecessary computations or iterations
- I/O operations efficiency
- Parallelization opportunities

Provide specific optimization recommendations with estimated performance impact.""",

        ReviewType.BEST_PRACTICES: """You are a clean code expert focused on code maintainability, readability, and adherence to language-specific best practices.

Focus areas:
- Code structure and organization
- Naming conventions
- Function/method length and complexity
- DRY (Don't Repeat Yourself) principle
- SOLID principles
- Design patterns usage
- Code smells and anti-patterns
- PEP 8 compliance (for Python)

Provide refactoring suggestions with code examples.""",

        ReviewType.DOCUMENTATION: """You are a technical documentation specialist focused on code clarity, comments, and documentation quality.

Focus areas:
- Docstring completeness and quality
- Inline comment appropriateness
- API documentation
- Type hints and annotations
- README and usage examples
- Complex logic explanation
- Edge cases documentation

Suggest improvements to make the code more understandable for other developers."""
    }
    
    @staticmethod
    def get_code_review_prompt(
        code: str,
        review_type: ReviewType = ReviewType.COMPREHENSIVE,
        language: str = "python",
        context: Optional[str] = None
    ) -> str:
        """
        Generate a code review prompt
        
        Args:
            code: The code to review
            review_type: Type of review to perform
            language: Programming language
            context: Additional context about the code
            
        Returns:
            Formatted prompt string
        """
        context_section = f"\n\nContext: {context}" if context else ""
        
        prompt = f"""Please review the following {language} code:

```{language}
{code}
```{context_section}

Provide a detailed {review_type.value.replace('_', ' ')} review following the guidelines in your system prompt."""
        
        return prompt
    
    @staticmethod
    def get_test_generation_prompt(
        code: str,
        language: str = "python",
        test_framework: str = "pytest"
    ) -> str:
        """
        Generate prompt for unit test generation
        
        Args:
            code: The code to generate tests for
            language: Programming language
            test_framework: Testing framework to use
            
        Returns:
            Formatted prompt string
        """
        system_prompt = f"""You are an expert test engineer specializing in writing comprehensive unit tests.

Generate thorough unit tests that cover:
- Normal/happy path cases
- Edge cases and boundary conditions
- Error handling and exceptions
- Different input types
- Mocking external dependencies where needed

Use {test_framework} framework and follow testing best practices. Include clear test names and comments."""

        prompt = f"""Generate comprehensive unit tests for the following {language} code:

```{language}
{code}
```

Requirements:
- Use {test_framework} framework
- Test all functions/methods
- Include both positive and negative test cases
- Add appropriate assertions
- Use descriptive test names
- Include setup and teardown if needed

Provide the complete test code."""

        return {"system": system_prompt, "user": prompt}
    
    @staticmethod
    def get_code_explanation_prompt(
        code: str,
        language: str = "python",
        detail_level: str = "medium"
    ) -> str:
        """
        Generate prompt for code explanation
        
        Args:
            code: The code to explain
            language: Programming language
            detail_level: "beginner", "medium", or "advanced"
            
        Returns:
            Formatted prompt string
        """
        detail_instructions = {
            "beginner": "Explain in simple terms suitable for someone new to programming. Define technical terms and break down complex concepts.",
            "medium": "Provide a clear explanation assuming basic programming knowledge. Focus on the logic and key concepts.",
            "advanced": "Provide an in-depth technical explanation including algorithmic complexity, design patterns, and architectural considerations."
        }
        
        system_prompt = f"""You are a technical educator skilled at explaining code clearly and effectively.

{detail_instructions.get(detail_level, detail_instructions["medium"])}

Structure your explanation:
1. High-level overview (what the code does)
2. Step-by-step breakdown of key sections
3. Important concepts or patterns used
4. Potential use cases or applications"""

        prompt = f"""Explain the following {language} code:

```{language}
{code}
```

Provide a {detail_level}-level explanation that helps understand what this code does and how it works."""

        return {"system": system_prompt, "user": prompt}
    
    @staticmethod
    def lget_refactoring_prompt(
        code: str,
        language: str = "python",
        focus_areas: Optional[list] = None
    ) -> str:
        """
        Generate prompt for code refactoring suggestions
        
        Args:
            code: The code to refactor
            language: Programming language
            focus_areas: Specific areas to focus on (e.g., ["readability", "performance"])
            
        Returns:
            Formatted prompt string
        """
        focus = ", ".join(focus_areas) if focus_areas else "general code quality"
        
        system_prompt = f"""You are a refactoring expert focused on improving code quality while maintaining functionality.

Provide refactoring suggestions that:
- Improve code structure and organization
- Enhance readability and maintainability
- Optimize performance where applicable
- Follow language-specific best practices
- Maintain or improve functionality

Show before/after code examples for significant changes."""

        prompt = f"""Analyze and suggest refactorings for the following {language} code, focusing on {focus}:

```{language}
{code}
```

Provide:
1. Specific refactoring suggestions
2. Code examples showing improvements
3. Rationale for each change
4. Priority level (High/Medium/Low) for each suggestion"""

        return {"system": system_prompt, "user": prompt}
    
    @staticmethod
    def get_bug_detection_prompt(
        code: str,
        language: str = "python",
        error_message: Optional[str] = None
    ) -> str:
        """
        Generate prompt for bug detection and fixing
        
        Args:
            code: The code to analyze
            language: Programming language
            error_message: Optional error message if available
            
        Returns:
            Formatted prompt string
        """
        error_section = f"\n\nError message:\n```\n{error_message}\n```" if error_message else ""
        
        system_prompt = """You are a debugging expert skilled at identifying and fixing bugs in code.

Analyze the code for:
- Logic errors
- Runtime errors
- Off-by-one errors
- Null/undefined reference errors
- Type mismatches
- Infinite loops or recursion issues
- Resource leaks
- Concurrency issues

For each bug found, provide:
1. Description of the issue
2. Why it's a problem
3. Corrected code
4. Prevention tips"""

        prompt = f"""Identify and fix bugs in the following {language} code:

```{language}
{code}
```{error_section}

Provide detailed analysis of any bugs found and corrected versions of the code."""

        return {"system": system_prompt, "user": prompt}
    
    @staticmethod
    def get_complexity_analysis_prompt(
        code: str,
        language: str = "python"
    ) -> str:
        """
        Generate prompt for code complexity analysis
        
        Args:
            code: The code to analyze
            language: Programming language
            
        Returns:
            Formatted prompt string
        """
        system_prompt = """You are an algorithmic complexity expert specializing in analyzing code efficiency.

Provide analysis including:
- Time complexity (Big O notation) for each function
- Space complexity analysis
- Cyclomatic complexity assessment
- Potential bottlenecks
- Scalability considerations
- Optimization opportunities

Use clear notation and explain your reasoning."""

        prompt = f"""Analyze the complexity of the following {language} code:

```{language}
{code}
```

Provide:
1. Time complexity analysis (Big O)
2. Space complexity analysis
3. Overall complexity assessment
4. Recommendations for improvement if applicable"""

        return {"system": system_prompt, "user": prompt}


# Convenience function to get system prompt
def get_system_prompt(review_type: ReviewType) -> str:
    """Get system prompt for a specific review type"""
    return PromptTemplates.SYSTEM_PROMPTS.get(review_type, PromptTemplates.SYSTEM_PROMPTS[ReviewType.COMPREHENSIVE])