
# We can loop over list, tuple, dictionary, strings, files, generators, etc.
# These are all iterables.
# If something needs to be iterable, it needs to have __iter__() method.
nums = [1,2,3]

# Prints the list of methods in the list class
print(dir(nums))

# For loop is calling __iter__() on the object and returning the iterator to loop over.
for num in nums:
    print(num)

# __iter__() method returns an iterator
# iterator is an object with a state that it remembers where it is during an iteration.
# iterators know how to get the next value. They do this by calling __next__() method

# Print the list of functions withing the iterator. 
# Notice that this has __next__() method in it.
# Iterators are also iterable. So, you'll see __iter__() method also in this list.
i_nums = nums.__iter__()
print(dir(i_nums))

# This is same as nums.__iter__()
i_nums = iter(nums)

# This is same as nums.__next__()
print(next(i_nums))
print(next(i_nums))
print(next(i_nums))

# Gives StopIteration error
# print(next(i_nums))

# An alternative way of writing loops
while True:
    try:
        item = next(i_nums)
        print(item)
    except StopIteration:
        break

class MyRange:
    def __init__(self, start, end):
        self.value = start
        self.end = end
    
    def __iter__(self):
        return self
    
    def __next__(self):
        if self.value >= self.end:
            raise StopIteration
        current = self.value
        self.value += 1
        return current

nums = MyRange(1, 10)
print(next(nums))

# Generators are iterators as well. __next__() and __iter__() are created automatically for you.