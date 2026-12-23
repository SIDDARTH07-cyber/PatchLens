def calculate():
    try:
        result = 10 / 0
        print("DEBUG:", result)
    except:
        print("Something went wrong")

calculate()