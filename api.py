from ninja import NinjaAPI, Schema
from typing import List, Optional
from datetime import date
from employees.models import Employee, Usuari
from django.shortcuts import *
from ninja.security import HttpBasicAuth, HttpBearer
from django.contrib.auth import authenticate as django_authenticate
import secrets

api = NinjaAPI()

# Autenticació bàsica
class BasicAuth(HttpBasicAuth):
    def authenticate(self, request, username, password):
        user = django_authenticate(username=username, password=password)
        if user:
            # Genera un token simple
            token = secrets.token_hex(16)
            user.auth_token = token
            user.save()
            return token
        return None
    
# Autenticació per Token Bearer
class AuthBearer(HttpBearer):
    def authenticate(self, request, token):
        try:
            user = Usuari.objects.get(auth_token=token)
            return user
        except Usuari.DoesNotExist:
            return None

@api.get("/hello")
def hello(request):
    return {"message": "Hello, world!"}

@api.get("/world")
def world(request):
    return {"message": "Welcome to the world!"}

#Serializer
class EmployeeOut(Schema):
    id: int
    first_name: str
    last_name: str
    department_id: int = None
    birthdate: Optional[date] = None

class EmployeeIn(Schema):
    first_name: str
    last_name: str
    department_id: int = None
    birthdate: Optional[date] = None


@api.get("/token", auth=BasicAuth())
def obtenir_token(request):
    return {
        "user": request.auth.username,
        "token": request.auth.auth_token
    }

@api.get("/employees", response=List[EmployeeOut], auth=AuthBearer()) #o basic auth
def list_employees(request):
    qs = Employee.objects.all()
    return qs


@api.get("/employee/{employee_id}", response=EmployeeOut)
def get_employee(request, employee_id: int):
    employee = get_object_or_404(Employee, id=employee_id)
    return employee

@api.post("/employees")
def create_employee(request, payload: EmployeeIn):
    employee = Employee.objects.create(**payload.dict())
    return {"id": employee.id}


