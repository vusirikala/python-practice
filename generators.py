
# yield keyword turns a regular function instead of generator function.
# Both these functions return val to the main program.
# The key difference between yield and return is what happens after the value is returned.
# With "return", after the value is sent to the main program, the function stops executing
# With "yield", after the value is sent to the main program, Python pauses the execution of the function.
# If the main program tells the function to resume, then the function will execute the code after the "yield" statement
# So the function can generate many values. The main program could request the next value when it wants.
def my_gen():
    val = 1
    yield val

def my_fn():
    val = 2
    return val


def gen_values():
    yield 1
    yield 2
    yield 3

# This will output a generator object.
# It knows how to produce values but doesn't produce until we ask it to.
gen_values_obj = gen_values()
print(next(gen_values_obj))
print(next(gen_values_obj))
print(next(gen_values_obj))

# This will cause StopIteration error
# print(next(gen_values_obj))

# This is another way of going through the generator's outputs.
# This way, we don't get StopIterator error. The loop stops when generate_values() no longer yields another result.
for value in gen_values():
    print(value)


# Do everything at once = eager valuation
def get_primes_list(start, end):
    # Storing this entire list will cost memory.
    # If we need to process the result on number at a time, storing the entire result would be wasteful.
    primes = []
    for num in range(start, end+1):
        if num < 2:
            continue
        is_prime = True
        for i in range(2, num):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)
    return primes

get_primes_list(50,100)


# Do only when asked = lazy valuation
def generate_primes_list(start, end):
    for num in range(start, end+1):
        if num < 2:
            continue
        is_prime = True
        for i in range(2, num):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            yield num

# Using generators, we separated the code into more modular, readable.
# We separated how some data is genrated with how the data is used.
for prime in generate_primes_list(50,100):
    print(prime)

# Gives the list of all items we can store in memory
l = list(generate_primes_list(50, 100))
print(l)