file = open("shoppinglist.txt", "r")
# Python reads the raw string "milk\nchccolate\nbottle"
contents = file.read()
file.close()
print(contents)

# repr(contents) returns the raw representation of contents
print(repr(contents))

items = contents.split("\n")
items.sort()
for item in items:
    print("- " + item)


items = "milk\neggs\nbread"
# In "w" mode, Python overwrites the file. The previous contents are erased.
file2 = open("groceries.txt", "w")
file2.write(items)
file2.close()


items = "milk\neggs\nbread"
# In "a" (append) mode, Python appends the new conents to the existing file.
file2 = open("groceries.txt", "a")
file2.write(items)
file2.close()

# This block makes sure the file.close() is implicitly called
with open("groceries.txt", "a") as file:
    file.write("\nbananas")