from pydantic import BaseModel
from typing import List

class Car(BaseModel):
    id: int
    name: str
    years: List[int]

print(f'Main App')

car_data = { 'id':1, 'name':"Yaris", 'years':[1998,2007] }

car = Car(**car_data)

print(car)