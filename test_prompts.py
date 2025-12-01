"""
Test script for prompt templates and LLM handler
Run this to verify your setup is working correctly
"""
import asyncio
from src.llm_handler import get_openai_handler
from src.prompt_templates import PromptTemplates, ReviewType, get_system_prompt
from src.utils import CodeValidator, get_file_info


# Sample code to test with
SAMPLE_CODE = """
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)

def find_max(numbers):
    max_num = numbers[0]
    for num in numbers:
        if num > max_num:
            max_num = num
    return max_num
"""


async def test_code_review():
    """Test comprehensive code review"""
    print("=" * 60)
    print("Testing Code Review")
    print("=" * 60)
    
    # Get LLM handler
    handler = get_openai_handler()
    
    # Get system prompt and user prompt
    system_prompt = get_system_prompt(ReviewType.COMPREHENSIVE)
    user_prompt = PromptTemplates.get_code_review_prompt(
        code=SAMPLE_CODE,
        review_type=ReviewType.COMPREHENSIVE,
        context="This is a utility module with helper functions"
    )
    
    print(f"\n📝 Analyzing code...\n")
    
    # Generate review
    response = await handler.generate_completion(
        prompt=user_prompt,
        system_prompt=system_prompt
    )
    
    print(response["content"])
    print(f"\n\n📊 Tokens used: {response['usage']['total_tokens']}")
    print("=" * 60)


async def test_test_generation():
    """Test unit test generation"""
    print("\n" + "=" * 60)
    print("Testing Unit Test Generation")
    print("=" * 60)
    
    handler = get_openai_handler()
    
    prompts = PromptTemplates.get_test_generation_prompt(
        code=SAMPLE_CODE,
        test_framework="pytest"
    )
    
    print(f"\n🧪 Generating unit tests...\n")
    
    response = await handler.generate_completion(
        prompt=prompts["user"],
        system_prompt=prompts["system"]
    )
    
    print(response["content"])
    print(f"\n\n📊 Tokens used: {response['usage']['total_tokens']}")
    print("=" * 60)


def test_code_validation():
    """Test code validation utilities"""
    print("\n" + "=" * 60)
    print("Testing Code Validation")
    print("=" * 60)
    
    validator = CodeValidator()
    
    # Test syntax validation
    is_valid, error = validator.validate_python_syntax(SAMPLE_CODE)
    print(f"\n✅ Syntax valid: {is_valid}")
    if error:
        print(f"❌ Error: {error}")
    
    # Test code metrics
    info = get_file_info(SAMPLE_CODE)
    print(f"\n📈 Code Metrics:")
    print(f"  - Total lines: {info['line_counts']['total']}")
    print(f"  - Code lines: {info['line_counts']['code']}")
    print(f"  - Comments: {info['line_counts']['comments']}")
    print(f"  - Blank lines: {info['line_counts']['blank']}")
    print(f"  - Estimated tokens: {info['estimated_tokens']}")
    print(f"  - Functions found: {len(info['functions'])}")
    
    for func in info['functions']:
        print(f"    • {func['name']}() at line {func['line_start']}")
    
    print("=" * 60)


async def test_different_review_types():
    """Test different types of reviews"""
    print("\n" + "=" * 60)
    print("Testing Different Review Types")
    print("=" * 60)
    
    handler = get_openai_handler()
    
    review_types = [
        ReviewType.SECURITY,
        ReviewType.PERFORMANCE,
        ReviewType.BEST_PRACTICES
    ]
    
    for review_type in review_types:
        print(f"\n🔍 Running {review_type.value.upper()} review...")
        
        system_prompt = get_system_prompt(review_type)
        user_prompt = PromptTemplates.get_code_review_prompt(
            code=SAMPLE_CODE,
            review_type=review_type
        )
        
        response = await handler.generate_completion(
            prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=1000  # Shorter for testing
        )
        
        print(f"\n{response['content'][:300]}...")  # Show first 300 chars
        print(f"(Tokens: {response['usage']['total_tokens']})")
        print("-" * 60)


async def main():
    """Run all tests"""
    print("\n🚀 Starting Code Review Assistant Tests\n")
    
    # Test 1: Code validation (no API call)
    test_code_validation()
    
    # Test 2: Comprehensive code review
    await test_code_review()
    
    # Test 3: Unit test generation
    await test_test_generation()
    
    # Test 4: Different review types
    await test_different_review_types()
    
    print("\n✅ All tests completed!\n")


if __name__ == "__main__":
    asyncio.run(main())