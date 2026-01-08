"""
Unit tests for the main module.

This module contains comprehensive tests for all functions in the main module.
"""

import pytest

from src.main import calculate_fibonacci, hello_world


class TestHelloWorld:
    """Test cases for the hello_world function."""

    def test_hello_world_default(self) -> None:
        """Test hello_world with default parameter."""
        result = hello_world()
        assert result == "Hello, World!"

    def test_hello_world_with_name(self) -> None:
        """Test hello_world with a specific name."""
        result = hello_world("Alice")
        assert result == "Hello, Alice!"

    def test_hello_world_with_empty_string(self) -> None:
        """Test hello_world with empty string."""
        result = hello_world("")
        assert result == "Hello, !"

    def test_hello_world_with_special_characters(self) -> None:
        """Test hello_world with special characters."""
        result = hello_world("John Doe!")
        assert result == "Hello, John Doe!!"


class TestCalculateFibonacci:
    """Test cases for the calculate_fibonacci function."""

    def test_fibonacci_zero(self) -> None:
        """Test Fibonacci calculation for n=0."""
        result = calculate_fibonacci(0)
        assert result == 0

    def test_fibonacci_one(self) -> None:
        """Test Fibonacci calculation for n=1."""
        result = calculate_fibonacci(1)
        assert result == 1

    def test_fibonacci_small_numbers(self) -> None:
        """Test Fibonacci calculation for small numbers."""
        expected_results = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
        for i, expected in enumerate(expected_results):
            result = calculate_fibonacci(i)
            assert (
                result == expected
            ), f"Fibonacci({i}) should be {expected}, got {result}"

    def test_fibonacci_large_number(self) -> None:
        """Test Fibonacci calculation for a larger number."""
        result = calculate_fibonacci(20)
        assert result == 6765

    def test_fibonacci_negative_number(self) -> None:
        """Test that Fibonacci raises ValueError for negative numbers."""
        with pytest.raises(ValueError, match="n must be non-negative"):
            calculate_fibonacci(-1)

    def test_fibonacci_negative_large_number(self) -> None:
        """Test that Fibonacci raises ValueError for large negative numbers."""
        with pytest.raises(ValueError, match="n must be non-negative"):
            calculate_fibonacci(-100)


class TestIntegration:
    """Integration tests combining multiple functions."""

    def test_hello_world_and_fibonacci_combination(self) -> None:
        """Test that both functions work together."""
        greeting = hello_world("Test")
        fib_result = calculate_fibonacci(5)

        assert greeting == "Hello, Test!"
        assert fib_result == 5

        # Combine them in a meaningful way
        combined_message = f"{greeting} The 5th Fibonacci number is {fib_result}."
        expected_message = "Hello, Test! The 5th Fibonacci number is 5."
        assert combined_message == expected_message


if __name__ == "__main__":
    pytest.main([__file__])
