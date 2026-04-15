import time

def timer_dec(base_fn):
    def enhanced_fn():
        start_time = time.time()
        base_fn()
        end_time = time.time()
        print(f"Task time: {end_time - start_time} seconds")
    return enhanced_fn

# This is equivalent to saying brew_tea = timer_dec(brew_tea)
@timer_dec
def brew_tea():
    print("Brewing tea")

brew_tea()





def timing_dec(base_fn):
    # *args <- All positional arguments packed into a tuple
    # **kwargs <- All keyword arguments packed into a dictionary
    def enhanced_fn(*args, **kwargs):
        start_time = time.time()
        # *args unpacks the tuple and passes it as individual arguments to base_fn
        # **kwargs unpacks the dictionary into individual keyword arguments
        base_fn(*args, **kwargs)
        end_time = time.time()
        print(f"Task time: {end_time - start_time} seconds")
    return enhanced_fn

@timing_dec
def make_tea(tea_type):
    print(f"Making tea {tea_type}")
    return f"Drink matcha {tea_type}"

# This will just print None.
# This is because the enhanced_fn doesn't pass along the return value computed in base_fn
print(make_tea("Cappuccino"))





def time_dec(base_fn):
    # *args <- All positional arguments packed into a tuple
    # **kwargs <- All keyword arguments packed into a dictionary
    def enhanced_fn(*args, **kwargs):
        start_time = time.time()
        # *args unpacks the tuple and passes it as individual arguments to base_fn
        # **kwargs unpacks the dictionary into individual keyword arguments
        result = base_fn(*args, **kwargs)
        end_time = time.time()
        print(f"Task time: {end_time - start_time} seconds")
        return result
    return enhanced_fn

@time_dec
def bring_tea(tea_type):
    print(f"Making tea {tea_type}")
    return f"Drink matcha {tea_type}"

print(bring_tea("Cappuccino"))
