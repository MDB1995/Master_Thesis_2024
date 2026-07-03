def max_profit(prices):
    if not prices:
        return 0

    min_price = float('inf')  # Initialize min_price to a very high value
    max_profit = 0  # Initialize max_profit to 0

    for price in prices:
        if price < min_price:
            min_price = price  # Update min_price if a new lower price is found
        elif price - min_price > max_profit:
            max_profit = price - min_price  # Update max_profit if a higher profit is found

    return max_profit

# Example usage:
prices = list(map(int, input("Enter stock prices separated by spaces: ").split()))
print(max_profit(prices))
