from query import *

if __name__=="__main__":
    connection = create_connection("206.83.40.93", "nutritioncalc", "BlueSky20241111", "nutritioncalc")
    
    food_description = input("Insert a food description")
    foodId = query_foodId(connection, food_description)
    print(foodId)
    nuInOneFood = query_foodInNutrients(connection, foodId)
    # nuInOneFood: List[tuple(nutrientId, amount, name, unit)
    nutriList = []
    for i in nuInOneFood:
        nutrientId = i[0]
        amount = i[1]
        nutrientName = i[2]
        unit = i[3]
        temp = {"name":i[2],"unit":i[3],"amount":i[1]}
        nutriList.append(temp)
    print(nutriList)
        