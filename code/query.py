import json
import mysql.connector
from mysql.connector import Error

#Connect to database
def create_connection(host_name, user_name, user_password, db_name):
    connection = None
    try:
        connection = mysql.connector.connect(
            host=host_name,
            user=user_name,
            passwd=user_password,
            database=db_name
        )
        print("Connection to MySQL DB successful")
    except Error as e:
        print(f"The error '{e}' occurred")
    return connection


def query_foodId(connection, food_description):
    cursor = connection.cursor()    
    try:
        sql_lookup = """
        SELECT foodId
        FROM foods
        WHERE description= %s
        """
        cursor.execute(sql_lookup, (food_description,))
        LookUp_foodId = cursor.fetchone()
        # LookUp_foodId: Tuple(167516,)
        if LookUp_foodId is None:
            print(f"No food found with description: {food_description}")
            return None
        foodId = LookUp_foodId[0]
        return(foodId)
    except Error as e:
        print(f"The error '{e}' occurred looking for foodId")

def query_foodInNutrients(connection, foodId):
    cursor = connection.cursor()
    try:
        sql_nutrients = """
        SELECT nutrientsInFood.nutrientId, amount,nutrients.name,nutrients.unit 
        FROM nutrientsInFood 
        JOIN nutrients on nutrients.nutrientId=nutrientsInFood.nutrientId 
        WHERE foodId=%s
        """
        cursor.execute(sql_nutrients, (foodId,))
        result = cursor.fetchall()
        # result: List[(nutrientId, amount)...]
        if result is None:
            print(f"No nutrient found with this foodId: {foodId}")
            return None
        return result
    except Error as e:
        print(f"The error '{e}' occurred looking for foodinNutrients")

def query_nutrientName(connection, nutrientId):
    cursor = connection.cursor()
    try:
        sql_nutrientName = """
            SELECT name, unit
            FROM nutrients
            WHERE nutrientId= %s
            """
        cursor.execute(sql_nutrientName, (nutrientId,))
        nutrient_name_unit = cursor.fetchone()
        # nutrient_name: Tuple(name, unit)
        if nutrient_name_unit is None:
            print(f"No nutrient found with this nutrientId: {nutrientId}")
            return None
        #print(nutrient_name_unit)
        return nutrient_name_unit
    except Error as e:
        print(f"The error '{e}' occurred looking for foodinNutrients")


if __name__=="__main__":
    connection = create_connection("206.83.40.93", "nutritioncalc", "BlueSky20241111", "nutritioncalc")
    
    food_description = input("Insert a food description")
    foodId = query_foodId(connection, food_description)
    print(foodId)
    nuInOneFood = query_foodInNutrients(connection, foodId)


    # nuInOneFood: List[(nutrientId, amount)
    for i in nuInOneFood:
        nutrientName = i[2]
        amount = i[1]
        unit=i[3]
#        name, unit = query_nutrientName(connection, nutrientId)
        print(f"{nutrientName}: {amount}{unit}")
