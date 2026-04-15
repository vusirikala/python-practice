from enum import Enum, Flag, auto

class Color(Enum):
    RED: str = 'R'
    GREEN: str = 'G'
    BLUE: str = 'B'

print(Color('R'))
print(Color.RED)
print(repr(Color.RED))
print(Color.RED.name)
print(Color.RED.value)


def create_car(color: Color) -> None:
    match color:
        case Color.RED:
            print(f"A red car")
        case Color.BLUE:
            print(f"A blue car")
        case Color.GREEN:
            print(f"A green car")
        case _:
            print("No car")


# With Flag, we can create combinations of enums.
class Size(Flag):
    SMALL: int = 1
    MEDIUM: int = 2
    BIG: int = 4
    LARGE: int = 8

small_or_big = Size.SMALL | Size.BIG
print(small_or_big)

# This will print 1 + 4 = 5
# This is why we have power of 2 assigned to the variants.
# If we assign 5 as value to another variant, then small_or_big would've pointed to that variant. 
print(small_or_big.value)


for size in small_or_big:
    print(size)

my_size = Size.SMALL
if my_size in small_or_big:
    print("Right size")
else:
    print("Incorrect size")



# This will auto assign value to each variant. 
# We don't have to manually assign power of 2s
# Because, we inherited from Flag, it will autoassign power of 2s.
# If we inherit from Enum, it would've have autoassigned 1,2,3,4
class Size2(Flag):
    SMALL: int = auto()
    MEDIUM: int = auto()
    BIG: int = auto()
    LARGE: int = auto()
    ALL: int = SMALL | MEDIUM | BIG | LARGE

print(Size2.SMALL.value)
print(Size2.MEDIUM.value)
print(Size2.BIG.value)
print(Size2.LARGE.value)