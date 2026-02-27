def is_armstrong_number(num):
    """
    Check if a number is an Armstrong number.
    An Armstrong number is a number that is equal to the sum of its own digits
    each raised to the power of the number of digits.

    Args:
        num (int): The number to check

    Returns:
        bool: True if the number is an Armstrong number, False otherwise
    """
    if not isinstance(num, int) or num < 0:
        return False

    # Convert to string to easily get number of digits
    num_str = str(num)
    num_digits = len(num_str)

    # Calculate sum of each digit raised to the power of num_digits
    total = sum(int(digit) ** num_digits for digit in num_str)

    return total == num


def main():
    """Main function to run the Armstrong number checker."""
    try:
        # Get input from user with validation
        user_input = input("Enter a number to check: ").strip()

        # Validate input is a non-negative integer
        if not user_input.isdigit():
            print("Error: Please enter a valid non-negative integer.")
            return

        number = int(user_input)

        # Check if it's an Armstrong number
        if is_armstrong_number(number):
            print(f"{number} is an Armstrong number!")
        else:
            print(f"{number} is not an Armstrong number.")

    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()
