from dataclasses import dataclass, field, InitVar
from typing import ClassVar

# __init__, __repr, __eq__ are automatically populdated due to dataclass decorator
# dataclass has a bunch of arguments you can configure to specify which set of class methods that need to automatically generated
@dataclass
class Point:
    x: int
    y: int

p = Point(1,2)
print(p)  # Point(x = 1, y = 2)


@dataclass
class InventoryItem:
    name: str
    unit_price: float
    quantity_on_hand: int = 0
    # To avoid intializing with default list [] because of the below problem, we initialize it with field.
    # We are giving as input the function that needs to be called anytime we initialize this class.
    sizes: list[str] = field(default_factory=list)

    # data class will not include this in any of the methods that it generates. It will simply ignore it because it is a class variable.
    class_var: ClassVar[int] = 100

    # Here, we get the same issue as before. This should be avoided.
    # colors: list[str] = field(default=["red"])

    def total_cost(self) -> float:
        return self.unit_price * self.quantity_on_hand

# Here, we use a list as a default value for the lst parameter. 
# We are storing a reference to the list as opposed to a new instance of the list during each call
# This is a bad practice in python we should avoid.
def func(lst = []):
    lst.append(1)
    print(lst)

func() # prints [1]
func() # prints [1, 1]


class Rectangle:
    def __init__(self, height, width):
        self.height = height
        self.width = width

@dataclass
class Square(Rectangle):
    side: float

    # The __init__ method that the dataclass generates won't automatically call __init__ method of Rectangle.
    # So, we need to do this manually by implementng __post__init. The __init__ method called by the dataclass will automatically call this.
    # We don't need this if Rectangle also had the @dataclass decorator.
    def __post_init__(self):
        super().__init__(self.side, self.side)


@dataclass
class C:
    i: int
    j: int | None = None

    # This variable will be included in the constructor. But it won't be included in any other methods.
    # It will be passed as parameter automatically to post init method.
    database: InitVar[str | None] = None

    def __post_init__(self, database):
        if self.j is None and database is not None:
            self.j = database.lookup('j')
c = C(10, database = {"j": "value"})

# This actually prints the whole description of the enhanced class
help(InventoryItem)


