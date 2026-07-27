import json
import mysql.connector
from mysql.connector import Error
from query import *

def query_likelyfood(connection, food_description):
    cursor = connection.cursor()    
    try:
        sql_lookup = """
        SELECT description
        FROM foods
        WHERE LOWER(description) LIKE %s;
        """
        cursor.execute(sql_lookup, ('%' + food_description + '%',))
        LikelyFood = cursor.fetchall()
        # LikelyFood: List[tuple(food,)]
        if LikelyFood is None:
            print(f"No likely food found with description: {food_description}")
            return None
        LikelyFood_list = []
        for i in LikelyFood:
            LikelyFood_list.append(i[0])
        return(LikelyFood_list)
    except Error as e:
        print(f"The error '{e}' occurred looking for foodId")

if __name__=="__main__":
    connection = create_connection("206.83.40.93", "nutritioncalc", "BlueSky20241111", "nutritioncalc")
    
    food_description = input("Insert a food description: ")
    foodId = query_foodId(connection, food_description)
    if foodId:
        print(foodId)
        nuInOneFood = query_foodInNutrients(connection, foodId)
        for i in nuInOneFood:
            nutrientId = i[0]
            amount = i[1]
            nutrientName = i[2]
            unit = i[3]
            print(f"{nutrientName}: {amount}{unit}")
    else:
        LikelyFood_list = query_likelyfood(connection, food_description.lower())
        if LikelyFood_list:
            print(f"Do you mean one of these?")
            for i in LikelyFood_list:
                print(i)