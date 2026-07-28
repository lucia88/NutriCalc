# NutriCalc

## Background
NutriCalc is a tool to calculate nutritional information for various foods.  It uses data extracted from the USDA foods database.

## system requirments
This project was desigend to run on Linux, but can run on any system that supports the below requiriments:

 - python 3.10.  It does not currently run on newer versions of Python.
 - Django library installed (pip3 install django)
 - MySQL server containing the USDA food database


## Config Setup 
Settings are contained within the `nutrition_calc/settings.py` file.  Secrets are expected to be contained within the secrets.py file.  This file must be created (it is not distributed with the code).  An example file; secrets.py.example is created for reference.

At a minium it is required to create secrets.py and provide the username, password and hostname of the database server.

## How to run

Once the above variable files have been created, the webserver can be invoked using: `/usr/bin/python3.10 ./manage.py runserver 0.0.0.0:8000`

The recommended way of running this server is to use SystemD, an example SystemD unit file is included for reference.