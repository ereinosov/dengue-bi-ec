from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
CRUDO = RAIZ / "datos" / "crudo"
LIMPIO = RAIZ / "datos" / "procesado"
INFORME = RAIZ / "docs" / "practica-ga"
LIMPIO.mkdir(parents=True, exist_ok=True)
INFORME.mkdir(parents=True, exist_ok=True)

casos = pd.read_csv(CRUDO / "caso_dengue.csv")
clima = pd.read_csv(CRUDO / "registro_climatico.csv")
interv = pd.read_csv(CRUDO / "intervencion_preventiva.csv")
cantones = pd.read_csv(CRUDO / "canton.csv")
clasif = pd.read_csv(CRUDO / "clasificacion_caso.csv")

problemas = []
nulos_antes = {"caso_dengue": int(casos.isna().sum().sum()),
               "registro_climatico": int(clima.isna().sum().sum()),
               "intervencion_preventiva": int(interv.isna().sum().sum())}
registros_antes = {"caso_dengue": len(casos), "registro_climatico": len(clima),
                   "intervencion_preventiva": len(interv)}
precip_antes = clima["precipitacion_mm"].copy()

def limites_iqr(serie):
    q1, q3 = serie.quantile(0.25), serie.quantile(0.75)
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr

n = casos.duplicated(subset="id_caso").sum()
casos = casos.drop_duplicates(subset="id_caso", keep="first")
problemas.append(("Casos duplicados", "id_caso", "drop_duplicates (se conserva el primero)", f"{n} filas eliminadas"))

es_iso = casos["fecha_notificacion"].str.match(r"^\d{4}-\d{2}-\d{2}$")
n = int((~es_iso).sum())
fecha = pd.to_datetime(casos["fecha_notificacion"].where(es_iso), format="%Y-%m-%d")
fecha = fecha.fillna(pd.to_datetime(casos["fecha_notificacion"].where(~es_iso), format="%d/%m/%Y"))
casos["fecha_notificacion"] = fecha.dt.date
iso = fecha.dt.isocalendar()
casos["anio"] = fecha.dt.year
casos["semana_epi"] = iso.week.values
problemas.append(("Fechas con formato dd/mm/aaaa", "fecha_notificacion", "to_datetime con formato explicito; anio y semana recalculados", f"{n} fechas unificadas a aaaa-mm-dd"))

original = casos["sexo"].copy()
casos["sexo"] = casos["sexo"].str.strip().str.upper()
n = int((original.notna() & (original != casos["sexo"])).sum())
problemas.append(("Sexo en minuscula o con espacios", "sexo", "str.strip() y str.upper()", f"{n} valores corregidos a M/F"))

inv = casos["edad"] > 120
n_iqr = int(((casos["edad"] < limites_iqr(casos["edad"].dropna())[0]) | (casos["edad"] > limites_iqr(casos["edad"].dropna())[1])).sum())
casos.loc[inv, "edad"] = pd.NA
problemas.append(("Edades imposibles (> 120)", "edad", "se pasan a nulo y se imputan con la mediana", f"{int(inv.sum())} edades corregidas ({n_iqr} fuera de la regla IQR)"))

inf, sup = limites_iqr(clima["precipitacion_mm"])
n = int((clima["precipitacion_mm"] > sup).sum())
clima["precipitacion_mm"] = clima["precipitacion_mm"].clip(upper=sup).round(1)
problemas.append(("Precipitaciones extremas", "precipitacion_mm", f"regla IQR: valores > {sup:.1f} mm se limitan a ese valor", f"{n} valores ajustados"))

n = int(casos["edad"].isna().sum())
casos["edad"] = casos["edad"].fillna(casos["edad"].median()).astype(int)
problemas.append(("Edad nula", "edad", "imputacion con la mediana", f"{n} nulos imputados"))

n = int(clima["temp_promedio"].isna().sum())
clima["temp_promedio"] = clima.groupby("id_canton")["temp_promedio"].transform(lambda s: s.fillna(s.median()))
problemas.append(("Temperatura nula", "temp_promedio", "imputacion con la mediana del canton", f"{n} nulos imputados"))

n = int(casos["sexo"].isna().sum())
problemas.append(("Sexo nulo", "sexo", "se conserva NULL (no se inventa el dato; el esquema lo permite)", f"{n} nulos conservados"))

n = int(interv["fecha_fin"].isna().sum())
problemas.append(("Fecha de fin nula", "fecha_fin", "se conserva NULL (significa plan en curso)", f"{n} nulos conservados"))

casos.to_csv(LIMPIO / "caso_dengue.csv", index=False)
clima.to_csv(LIMPIO / "registro_climatico.csv", index=False)
interv.to_csv(LIMPIO / "intervencion_preventiva.csv", index=False)
cantones.to_csv(LIMPIO / "canton.csv", index=False)

for nombre in ["entidad_publica", "clasificacion_caso", "tipo_intervencion"]:
    pd.read_csv(CRUDO / f"{nombre}.csv").to_csv(LIMPIO / f"{nombre}.csv", index=False)

tabla1 = pd.DataFrame({
    "Dataset": list(registros_antes),
    "Registros generados": list(registros_antes.values()),
    "Nulos iniciales": list(nulos_antes.values()),
    "Nulos tras preprocesado": [int(casos.isna().sum().sum()), int(clima.isna().sum().sum()), int(interv.isna().sum().sum())],
    "Registros tras preprocesado": [len(casos), len(clima), len(interv)],
})
tabla1.to_csv(INFORME / "tabla_registros_nulos.csv", index=False)
pd.DataFrame(problemas, columns=["Problema detectado", "Columna afectada", "Tecnica aplicada", "Resultado"]).to_csv(INFORME / "tabla_problemas.csv", index=False)
print(tabla1.to_string(index=False)); print()
for p in problemas: print(" - ", " | ".join(p))

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].hist(precip_antes, bins=40, color="gray", edgecolor="black")
ax[0].set_title("Precipitacion semanal ANTES (mm)"); ax[0].set_xlabel("mm"); ax[0].set_ylabel("Frecuencia")
ax[1].hist(clima["precipitacion_mm"], bins=40, color="gray", edgecolor="black")
ax[1].set_title("Precipitacion semanal DESPUES (mm)"); ax[1].set_xlabel("mm")
plt.tight_layout(); plt.savefig(INFORME / "grafico_precipitacion.png", dpi=150); plt.close()

conteo = casos["id_clasificacion"].map(dict(zip(clasif["id_clasificacion"], clasif["nombre"]))).value_counts()
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(conteo.index, conteo.values, color="gray", edgecolor="black")
ax.set_title("Casos por clasificacion (tras preprocesado)"); ax.set_ylabel("Casos")
plt.xticks(rotation=10); plt.tight_layout(); plt.savefig(INFORME / "grafico_clasificacion.png", dpi=150); plt.close()
print("\nGraficos y tablas guardados en docs/practica-ga/")
