def count_misplaced_students(heights):
    expected = sorted(heights)  # Get the expected non-decreasing order
    count = 0  # Counter for misplaced students

    for i in range(len(heights)):
        if heights[i] != expected[i]:  # Compare each student with expected order
            count += 1

    return count  # Return the count of misplaced students

# Taking input from user
n = int(input("Enter the number of students: "))  # Number of students
heights = list(map(int, input("Enter the heights separated by spaces: ").split()))  # List of heights

# Check if input length matches n
if len(heights) != n:
    print("Error: Number of heights does not match the number of students.")
else:
    result = count_misplaced_students(heights)
    print("Number of misplaced students:", result)
