from django.shortcuts import render
from django.http import HttpResponse,JsonResponse 
from django.db.models import Q
import json
from django.views.decorators.csrf import csrf_exempt
from .models import clientes

# Create your views here.
def hola_mundo(request):
    return HttpResponse("Hola Mundo, Bienvenidos a Progra III")


def saludoNombre(request, nombre, edad):
    return HttpResponse(f"Hola {nombre}, tu edad es {edad}, Bienvenidos a Progra III")

def index(request):
    return render(request, 'index.html')

def vistas(request, form):
    return render(request, f"{form}.html")

def buscar_clientes(request, buscar=""):
    datos = clientes.objects.filter(
        Q(nombre__icontains=buscar) | Q(codigo__icontains=buscar)
    ).values()
    return JsonResponse({'datos': list(datos)})

@csrf_exempt
def guardar_cliente(request):
    if request.method=="POST":
        datos = json.loads(request.body)  
        accion = datos.get("accion")
        if( accion=="nuevo" ):
            editCliente = clientes.objects.create(
                codigo=datos.get("codigo"),
                nombre=datos.get("nombre"),
                direccion=datos.get("direccion"),
                telefono=datos.get("telefono"),
                email=datos.get("email"),
                tipo=datos.get("tipo")
            )
        elif( accion=="modificar" or accion=="eliminar" ):
            try:
                editCliente = clientes.objects.get(id=datos.get("idCliente"))
            except (clientes.DoesNotExist, ValueError, TypeError):
                return JsonResponse({'msg':'Cliente no encontrado'})
            if( accion=="modificar" ):
                editCliente.codigo=datos.get("codigo")
                editCliente.nombre=datos.get("nombre")
                editCliente.direccion=datos.get("direccion")
                editCliente.telefono=datos.get("telefono")
                editCliente.email=datos.get("email")
                editCliente.tipo=datos.get("tipo")
                editCliente.save()
            else:
                idEliminado = editCliente.id
                editCliente.delete()
                return JsonResponse({'msg':'ok', 'id': idEliminado})
        else:
            return JsonResponse({'msg':'Accion no valida'})
        return JsonResponse({'msg':'ok', 'id': editCliente.id})
    else:
        return JsonResponse({'msg':'Metodo no permitido'})
