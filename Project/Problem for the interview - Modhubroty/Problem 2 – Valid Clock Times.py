def count_valid_times(time: str) -> int:
    count = 1

    # Calculate possible values for the hour part
    if time[0] == '?' and time[1] == '?':
        count *= 24  # 00 to 23 (24 possibilities)
    elif time[0] == '?':
        if '0' <= time[1] <= '3':
            count *= 3  # 0, 1, 2
        else:
            count *= 2  # 0, 1
    elif time[1] == '?':
        if time[0] == '2':
            count *= 4  # 0, 1, 2, 3
        else:
            count *= 10  # 0 to 9

    # Calculate possible values for the minute part
    if time[3] == '?' and time[4] == '?':
        count *= 60  # 00 to 59 (60 possibilities)
    elif time[3] == '?':
        count *= 6  # 0 to 5
    elif time[4] == '?':
        count *= 10  # 0 to 9

    return count

# Example usage:
time = input("Enter time in hh:mm format with ?: ")
print(count_valid_times(time))
