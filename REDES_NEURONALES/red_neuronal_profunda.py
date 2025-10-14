import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import warnings
warnings.filterwarnings("ignore")
import re
import chardet  # Character encoding detection
from datetime import datetime
import seaborn as sns

norte = pd.read_csv("../archivo_norte.csv")
south = pd.read_csv("../sales_south.csv")

print("="*70)
print("Estructura norte", norte.columns.tolist())
print("Estructura sur", south.columns.tolist())


print("="*70)

#mapeo de columnas
norte_normalizado = norte.rename(columns={
    "Fecha": "fecha",
    'Cliente ID': 'cliente_id',
    "Producto": "producto",
    "Cantidad": "cantidad",
    "Precio Unitario": "precio_unitario",
    "Region": "region"
})
south_normalizado = south.rename(columns={
    "date": "fecha",
    "customer_code": "cliente_id",
    "item_description": "producto",
    "quantity": "cantidad",
    "unit_price": "precio_unitario",
    "store_location": "region"
})
print("="*70)
norte_normalizado["fecha"] = pd.to_datetime(norte_normalizado["fecha"])
south_normalizado["fecha"] = pd.to_datetime(south_normalizado['fecha'])

print("Estandarizacion de tipos de datos")
norte_normalizado["precio_unitario"] = norte_normalizado['precio_unitario'].astype(float) # paso los valores a float
south_normalizado["precio_unitario"] = south_normalizado['precio_unitario'].astype(float)

def normalizar_cliente_id(cliente_id):
    import re
    numero = re.findall(r"\d+", str(cliente_id))[0]
    return f"CLIENTE_{numero.zfill(3)}"

norte_normalizado["cliente_id"] = norte_normalizado['cliente_id'].apply(normalizar_cliente_id)
south_normalizado["cliente_id"] = south_normalizado['cliente_id'].apply(normalizar_cliente_id)

def normalizar_region(region):
    region_str = str(region).upper().strip()
    if "NORTE" in region_str or "NORTH" in region_str or "NO" in region_str:
        return "NORTE"
    elif "SUR" in region_str or "SOUTH" in region_str or "SO" in region_str:
        return "SUR"
    else:
        return region_str
norte_normalizado["region"] = norte_normalizado['region'].apply(normalizar_region)
south_normalizado["region"] = south_normalizado['region'].apply(normalizar_region)
print(norte_normalizado,south_normalizado)

casdasdasdasd = pd.concat([norte_normalizado, south_normalizado],ignore_index=True)

print(casdasdasdasd)