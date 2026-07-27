from django.shortcuts import render

from django.http import HttpResponse
import json
import mysql.connector
#from query import *
from mysql.connector import Error
from django.views.decorators.csrf import csrf_exempt

from secrets import *

@csrf_exempt
def ajax_nutrients_singlefood_page(request):
  connection=create_connection(dbHost, "nutritioncalc", dbPassword, "nutritioncalc")

  foodId=request.POST.get('foodId', '')

  nutrients=query_foodInNutrients(connection, foodId)
  nutriDictionary = []
  for i in nutrients:
    temp = {"nutriname": i[2], "amount": i[1], "unit": i[3]}
    nutriDictionary.append(temp)

  return HttpResponse(json.dumps(nutriDictionary))

@csrf_exempt
def ajax_nutrients_multifood_nutrients_page(request):

  data=request.POST.get('data', '')

  # Convert json string to python dict
  data=json.loads(data)

  # Connect to database
  connection=create_connection(dbHost, "nutritioncalc", dbPassword, "nutritioncalc")
  
  outputDict=[]
  tempDict = {}
  
  # Preload nutrients
  for nutrient in data['nutrients']:
    nutrientData=query_nutrientId(connection, nutrient['nutrientId'])
    tempDict[int(nutrient['nutrientId'])]={"name": nutrientData[1], "amount": 0, "id":nutrient['nutrientId']}

  for food in data['foods']:
    sql="SELECT nutrients.nutrientId,nutrientsInFood.amount,nutrients.name FROM nutrientsInFood JOIN nutrients on nutrientsInFood.nutrientId=nutrients.nutrientId where foodId={foodId}".format(foodId=food['foodId'])
    cursor = connection.cursor()
    cursor.execute(sql)
    result = cursor.fetchall()
    
    if result is None:
      print("No nutrient found with this foodId: {foodId}".format(foodId=food['foodId']))
      return None 

    for nutrient in result: #nutrient[Id, amount(database), name]
    #calculate each nutreint based on customed amount
      if food['foodAmount'] == 0:
        realAmount=0
      else:  
        realAmount=(float(food['foodAmount'])/100)*float(nutrient[1])

      if nutrient[0] in tempDict:
        tempDict[nutrient[0]]['amount']+=realAmount
      else:
        tempDict[nutrient[0]]={'amount': realAmount,'name':nutrient[2],'id':nutrient[0]}

  for nutrient in tempDict:
    nutrientData=query_nutrientId(connection, tempDict[nutrient]['id'])
    if len(data['nutrients']) < 1:
      outputDict.append({"name": tempDict[nutrient]['name'], "amount": round(tempDict[nutrient]['amount'],2),"units":nutrientData[2]})
    for d in data['nutrients']:
      if str(d['nutrientId']) == str(tempDict[nutrient]['id']):
        outputDict.append({"name": tempDict[nutrient]['name'], "amount": round(tempDict[nutrient]['amount'],2),"units":nutrientData[2]})

  output=json.dumps(outputDict)

  return HttpResponse(output)

def singlefood_page(request):

  header=readStaticFile("header.html")
  scripts=readStaticFile("scripts.html")

  connection=create_connection(dbHost, "nutritioncalc", dbPassword, "nutritioncalc")
  allFoods=query_allfood(connection, '')
  foodList = []
  for i in allFoods:
      temp = {"id":i['id'],"description":i['description']}
      foodList.append(temp)

  context={
    "header":header,
    "scripts":scripts,
    "foods":foodList
  }

  return render(request, 'singlefood.html',context=context)

def landing_page(request):
  # connect to the database
  connection=create_connection(dbHost, "nutritioncalc", dbPassword, "nutritioncalc")

  # Use helper function to look for any foods that match the entered descrption
  allFoods=query_allfood(connection, '')

  allNutrients=listAllNutrients(connection)

  nutrientList=[]
  for i in allNutrients:
    temp = {"id":i[0],"description":i[2]}
    nutrientList.append(temp)
  
  # Build a list in the correct format for django to dislay it
  foodList = []
  for i in allFoods:
      temp = {"id":i['id'],"description":i['description']}
      foodList.append(temp)

  # Read the contents of out static files to be included on every page
  header=readStaticFile("header.html")
  scripts=readStaticFile("scripts.html")

  # This dict is used by Django when templating the HTML
  context={
    "foods":foodList,
    "nutrients":nutrientList,
    "header":header,
    "scripts":scripts
  }


  return render(request, 'searchFood.html',context=context)
#  return render(request, 'test.html',context)


def list_foods(request):
  context={}
  return render(request, 'listFoods.html',context=context)


# Called when the /searchFoods page is visited
# Get food description from http POST
@csrf_exempt
def search_foods(request):
  # connect to the database
  connection=create_connection(dbHost, "nutritioncalc", dbPassword, "nutritioncalc")

  # we get this from the landing_page where the user enters a food description into the search box
  description=request.POST.get('description', '')

  # Use helper function to look for any foods that match the entered descrption
  likelyFoods=query_likelyfood(connection, description)
  print(likelyFoods)

  # Build a list in the correct format for django to dislay it
  foodList = []
  for i in likelyFoods:
      temp = {"id":i['id'],"description":i['description']}
      foodList.append(temp)


  # This dict is used by Django when templating the HTML
  context={
    "foods":foodList
  }

  return render(request, 'list_foods.html',context=context)

  #return HttpResponse(likelyFoods)



# Called when the /listFoodNutrients page is visited
# Display all the nutrients for a given food ID
def list_nutrients(request):
  # This get's the ID from the URL (exmaple /listFoodNutrients?id=1234)
  id = request.GET.get('id', '')

  # Connect to the database
  connection=create_connection(dbHost, "nutritioncalc", dbPassword, "nutritioncalc")

  # Get the food description form the ID
  foodDescription = query_foodId(connection, id)

  # use the ID to get the nutrients in the food
  nuInOneFood = query_foodInNutrients(connection, id)

  # Build a list in the correct format for django to dislay it
  nutriList = []
  for i in nuInOneFood:
      nutrientId = i[0]
      amount = i[1]
      nutrientName = i[2]
      unit = i[3]
      temp = {"name":i[2],"unit":i[3],"amount":i[1]}
      nutriList.append(temp)

  # This dict is used by Django when templating the HTML
  context={
    "foodName":foodDescription[0],
    "nutrients":nutriList
  }
  return render(request, 'displayFoodNutrients.html',context=context)




####################################################################################
#
#
#                   Helper Functions
#
#
###################################################################################

def merge_dictionaries(dict1, dict2):
    combined_dict = dict1.copy()  # Start with a copy of the first dictionary
    for key, value in dict2.items():
        if key in combined_dict:
            # If the key exists in both dictionaries and values are also dictionaries, merge them recursively
            if isinstance(combined_dict[key], dict) and isinstance(value, dict):
                combined_dict[key] = merge_dictionaries(combined_dict[key], value)
            # If the key exists in both dictionaries but values are not dictionaries, add them
            else:
                combined_dict[key] += value
        else:
            # If the key does not exist in the first dictionary, simply add it
            combined_dict[key] = value
    return combined_dict

def listAllNutrients(connection):
  cursor = connection.cursor()
  query = "SELECT nutrientId,nutrientNumber,name FROM nutrients"
  cursor.execute(query)
  result = cursor.fetchall()

  return result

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

        if result is None:
            print(f"No nutrient found with this foodId: {foodId}")
            return None
        return result
    except Error as e:
        print(f"The error '{e}' occurred looking for foodinNutrients")

# This will take a description and search the database for anyhting that matches
def query_likelyfood(connection, food_description):
    cursor = connection.cursor()    
    try:
        sql_lookup = """
        SELECT description,foodId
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
            likelyFood={
              "description":i[0],
              "id":i[1]
            }
            LikelyFood_list.append(likelyFood)
        return(LikelyFood_list)
    except Error as e:
        print(f"The error '{e}' occurred looking for foodId")

def query_allfood(connection, food_description):
    cursor = connection.cursor()    
    try:
        sql_lookup = """
        SELECT description,foodId
        FROM foods;
        """
        cursor.execute(sql_lookup)
        LikelyFood = cursor.fetchall()
        # LikelyFood: List[tuple(food,)]
        if LikelyFood is None:
            print(f"No likely food found with description: {food_description}")
            return None
        LikelyFood_list = []
        for i in LikelyFood:
            likelyFood={
              "description":i[0],
              "id":i[1]
            }
            LikelyFood_list.append(likelyFood)
        return(LikelyFood_list)
    except Error as e:
        print(f"The error '{e}' occurred looking for foodId")


# This will take a food ID and give us all the information about the food
def query_foodId(connection, id):
  cursor = connection.cursor()    
  try:
      sql_lookup = """
      SELECT description,class,servingWeight
      FROM foods
      WHERE foodId=%s;
      """
      cursor.execute(sql_lookup, (id,))
      result = cursor.fetchone()
      if result is None:
          print(f"No food found with foodId: {foodId}")
          return None
      return result
  except Error as e:
      print(f"The error '{e}' occurred looking for foodId")

# This will take a nutrient ID and give us all the information about it
def query_nutrientId(connection, id):
  cursor = connection.cursor()    
  try:
      sql_lookup = """
      SELECT nutrientId,name,unit,nutrientNumber
      FROM nutrients
      WHERE nutrientId=%s;
      """
      cursor.execute(sql_lookup, (id,))
      result = cursor.fetchone()
      if result is None:
          print(f"No nutrient found with nutrientId: {foodId}")
          return None
      return result
  except Error as e:
      print(f"The error '{e}' occurred looking for nutrientId")


# This is a helper function to open a text file and return the contents
def readStaticFile(file):
  f = open(f'static/{file}', 'r')
  file_contents = f.read()
  f.close()
  return file_contents
