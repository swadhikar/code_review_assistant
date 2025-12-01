from enum import Enum


class ReviewTypeEnum(str, Enum):
    COMPREHENSIVE = "comprehensive"
    SECURITY = "security"
    PERFORMANCE = "performance"
    BEST_PRACTICES = "best_practices"
    DOCUMENTATION = "documentation"
    BUG_DETECTION = "bug_detection"
    COMPLEXITY = "complexity"


class LanguageEnum(str, Enum):
    PYTHON = "python"


class DetailLevelEnum(str, Enum):
    BEGINNER = "beginner"
    MEDIUM = "medium"
    ADVANCED = "advanced"