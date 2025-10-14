import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import warnings
warnings.filterwarnings("ignore")
import re 
import chardet  # Character encoding detection      
from datetime import datetime
import seaborn as sns 

print("="*70)
print("ETL - Extracción, Transformación y Carga de Datos")
print("="*70)

#extracción de datos
norte = pd.read_csv("archivo_norte.csv")
centro = pd.read_csv("ventas_centro.csv", sep=";")
south = pd.read_csv("sales_south.csv")

#Esto permite ver las primeras filas de cada DataFrame
print("Estructura norte:", norte.columns.tolist())
print("Estructura centro:", centro.columns.tolist())
print("Estructura sur:", south.columns.tolist())
print("="*70)
#Transformación de datos




#==========================================NORMALIZACION=================================================
#Estandarización de nombres de columnas
norte_normalizado = norte.rename(columns={
'Fecha': 'fecha',
    'Cliente ID': 'cliente_id',
    'Producto': 'producto',
    'Cantidad': 'cantidad',
    'Precio Unitario': 'precio_unitario',
    'Region': 'region'  
})

centro_normalizado = centro.rename(columns={
    'FECHA': 'fecha',
    'CLIENTE': 'cliente_id',
    'ARTICULO': 'producto',
    'CANT': 'cantidad',
    'PRECIO': 'precio_unitario',
    'TIENDA': 'region'
})

south_normalizado = south.rename(columns={
    'date': 'fecha',
    'customer_code': 'cliente_id',
    'item_description': 'producto',
    'quantity': 'cantidad',
    'unit_price': 'precio_unitario',
    'store_location': 'region'
})
print("="*70)
print("Estructura norte normalizado:", norte_normalizado.columns.tolist())
print("Estructura centro normalizada:", centro_normalizado.columns.tolist())
print("Estructura sur normalizada:", south_normalizado.columns.tolist())


print("NORMALIZACION DE FECHAS")
#Estandarización de formatos de fecha
norte_normalizado["fecha"] = pd.to_datetime(norte_normalizado["fecha"])
centro_normalizado["fecha"] = pd.to_datetime(centro_normalizado['fecha'])
south_normalizado["fecha"] = pd.to_datetime(south_normalizado['fecha'])



print("="*70)

print("="*70)
print("Estandarizacion de tipos de datos")
norte_normalizado["precio_unitario"] = norte_normalizado['precio_unitario'].astype(float) # paso los valores a float
south_normalizado["precio_unitario"] = south_normalizado['precio_unitario'].astype(float)
centro_normalizado["precio_unitario"] = centro_normalizado['precio_unitario'].str.replace(',', '.').astype(float)
print("="*70)

#estandarizacion del id del cliente

def normalizar_cliente_id(cliente_id):
    import re
    numero = re.findall(r"\d+", str(cliente_id))[0]
    return f"CLIENTE_{numero.zfill(3)}"


norte_normalizado["cliente_id"] = norte_normalizado['cliente_id'].apply(normalizar_cliente_id)
centro_normalizado["cliente_id"] = centro_normalizado['cliente_id'].apply(normalizar_cliente_id)
south_normalizado["cliente_id"] = south_normalizado['cliente_id'].apply(normalizar_cliente_id)
print("="*70)

def normalizar_region(region):
    region_str = str(region).upper().strip()
    if "NORTE" in region_str or "NORTH" in region_str or "NO" in region_str:
        return "NORTE"
    elif "CENTRO" in region_str or "CENTER" in region_str:
        return "CENTRO"
    elif "SUR" in region_str or "SOUTH" in region_str or "SO" in region_str:
        return "SUR"
    else:
        return region_str

norte_normalizado["region"] = norte_normalizado['region'].apply(normalizar_region)
centro_normalizado["region"] = centro_normalizado['region'].apply(normalizar_region)
south_normalizado["region"] = south_normalizado['region'].apply(normalizar_region)
print("="*70)
print(centro_normalizado,norte_normalizado,south_normalizado)
#==========================================NORMALIZACION=================================================

#logica del negocio

for df in [norte_normalizado, centro_normalizado, south_normalizado]:
    df['año'] = df['fecha'].dt.year
    df['mes'] = df['fecha'].dt.month
    df["dia_semana"] = df["fecha"].dt.day_name()

norte_normalizado["venta_total"] = norte_normalizado['cantidad'] * norte_normalizado['precio_unitario']
centro_normalizado["venta_total"] = centro_normalizado['cantidad'] * centro_normalizado['precio_unitario']
south_normalizado['venta_total'] = south_normalizado["cantidad"] * south_normalizado['precio_unitario']

print(centro_normalizado,norte_normalizado,south_normalizado)

df_consolidado = pd.concat([norte_normalizado, centro_normalizado, south_normalizado], 
                           ignore_index=True) # Unir los tres DataFrames en uno solo, ignorando los índices originales

print(f"Datos consolidados: {df_consolidado.shape[0]} filas")
print("="*70)
ventas_region = df_consolidado.groupby("region")["venta_total"].sum().sort_values(ascending=False)
print("las ventas por region son:" , ventas_region)
top_3productos = df_consolidado.groupby("producto")["venta_total"].sum().sort_values(ascending=False).head(3)
print("Los 3 productos con mayores ventas son:", top_3productos)
mejores_clientes = df_consolidado.groupby("cliente_id")["venta_total"].sum().sort_values(ascending=False).head(5)
print("Los 5 mejores clientes son:", mejores_clientes)

#diagrama de barras
fig, ax = plt.subplots()
ax.barh(ventas_region.index, ventas_region.values, color=['blue', 'orange', 'green'])
ax.set_xlabel("Ventas Totales")
ax.set_ylabel("Región")
ax.set_title("Ventas Totales por Región")
plt.tight_layout()
plt.show()
#diagrama de lineas
todos_los_meses = pd.period_range(df_consolidado['fecha'].min(), df_consolidado['fecha'].max(), freq='M')
ventas_por_mes = df_consolidado.groupby(df_consolidado['fecha'].dt.to_period('M'))['venta_total'].sum()

# Reindexar la serie de ventas para incluir todos los meses, rellenando con 0 donde falte
ventas_por_mes = ventas_por_mes.reindex(todos_los_meses, fill_value=0)

plt.figure(figsize=(10, 6))
plt.plot(ventas_por_mes.index.astype(str), ventas_por_mes.values, color='skyblue', marker='o')
plt.title('Tendencia de Ventas por Mes', fontsize=16, fontweight='bold')
plt.xlabel('Mes')
plt.ylabel('Ventas Totales ($)')
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

#diagrama de barras
fig, ax = plt.subplots()
ax.barh(top_3productos.index, top_3productos.values, color=['blue', 'orange', 'green'])
ax.set_xlabel("Ventas Totales")
ax.set_ylabel("Producto")
ax.set_title("Ventas Totales por Producto")
plt.tight_layout()
plt.show()

plt.figure(figsize=(10, 6))
sns.histplot(df_consolidado['precio_unitario'], bins=20, kde=True, color='skyblue')
plt.title('Distribución de Precios - Histograma con KDE')
plt.xlabel('Precio Unitario')
plt.ylabel('Frecuencia')
plt.tight_layout()
plt.show()