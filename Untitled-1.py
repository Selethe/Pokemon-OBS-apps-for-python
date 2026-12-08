filters = [7, 3, 5]

for number in range(1, 101):
	if all(number % divisor != 0 for divisor in filters):
		print(number)
