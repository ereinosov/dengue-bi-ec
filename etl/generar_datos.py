from pathlib import Path
import numpy as np
import pandas as pd

SEMILLA = 42
RAIZ = Path(__file__).resolve().parent.parent
CSV_DIR = RAIZ / "datos" / "crudo"
JSON_DIR = RAIZ / "datos" / "json"
CSV_DIR.mkdir(parents=True, exist_ok=True)
JSON_DIR.mkdir(parents=True, exist_ok=True)

np.random.seed(SEMILLA)

N_CASOS = 500
ANIO = 2025
SEMANAS = range(2, 14)

cantones = [
    ("Quevedo", "Los Rios"), ("Guayaquil", "Guayas"), ("Manta", "Manabi"),
    ("Quito", "Pichincha"), ("Cuenca", "Azuay"), ("Loja", "Loja"),
    ("Machala", "El Oro"), ("Portoviejo", "Manabi"), ("Esmeraldas", "Esmeraldas"),
    ("Ambato", "Tungurahua"), ("Riobamba", "Chimborazo"), ("Ibarra", "Imbabura"),
    ("Santo Domingo", "Santo Domingo de los Tsachilas"), ("Babahoyo", "Los Rios"),
    ("Milagro", "Guayas"), ("Duran", "Guayas"), ("Daule", "Guayas"),
    ("Samborondon", "Guayas"), ("Pasaje", "El Oro"), ("Santa Rosa", "El Oro"),
    ("Chone", "Manabi"), ("Montecristi", "Manabi"), ("Jipijapa", "Manabi"),
    ("Atacames", "Esmeraldas"), ("Quininde", "Esmeraldas"), ("Tena", "Napo"),
    ("Lago Agrio", "Sucumbios"), ("Francisco de Orellana", "Orellana"),
    ("Zamora", "Zamora Chinchipe"), ("Latacunga", "Cotopaxi"),
    ("Guaranda", "Bolivar"), ("Azogues", "Canar"), ("Tulcan", "Carchi"),
    ("Salinas", "Santa Elena"), ("Santa Elena", "Santa Elena"),
    ("La Libertad", "Santa Elena"), ("Vinces", "Los Rios"),
    ("Ventanas", "Los Rios"), ("Buena Fe", "Los Rios"), ("Naranjal", "Guayas"),
]
canton = pd.DataFrame({
    "id_canton": range(1, len(cantones) + 1),
    "nombre": [c[0] for c in cantones],
    "provincia": [c[1] for c in cantones],
    "poblacion": np.random.randint(20_000, 2_500_000, len(cantones)),
    "latitud": np.round(np.random.uniform(-4.5, 1.0, len(cantones)), 6),
    "longitud": np.round(np.random.uniform(-80.5, -77.5, len(cantones)), 6),
})

entidad_publica = pd.DataFrame({
    "id_entidad": [1, 2, 3, 4],
    "nombre": ["Ministerio de Salud Publica", "Direccion Distrital de Salud",
               "GAD Municipal", "Cruz Roja Ecuatoriana"],
    "nivel": ["nacional", "distrital", "municipal", "municipal"],
})
clasificacion_caso = pd.DataFrame({
    "id_clasificacion": [1, 2, 3],
    "nombre": ["Dengue sin signos de alarma", "Dengue con signos de alarma", "Dengue grave"],
})
tipo_intervencion = pd.DataFrame({
    "id_tipo": [1, 2, 3, 4],
    "nombre": ["Fumigacion", "Eliminacion de criaderos", "Campana educativa", "Visita domiciliaria"],
})

pesos_canton = canton["poblacion"] / canton["poblacion"].sum()
fechas_posibles = pd.date_range("2025-01-06", "2025-03-30")
pesos_fecha = np.ones(len(fechas_posibles)) / len(fechas_posibles)
fechas = np.random.choice(fechas_posibles, N_CASOS, p=pesos_fecha)
fechas = pd.to_datetime(fechas)
iso = fechas.isocalendar()
clasif = np.random.choice([1, 2, 3], N_CASOS, p=[0.85, 0.13, 0.02])
caso_dengue = pd.DataFrame({
    "id_caso": range(1, N_CASOS + 1),
    "id_canton": np.random.choice(canton["id_canton"], N_CASOS, p=pesos_canton),
    "id_clasificacion": clasif,
    "fecha_notificacion": fechas,
    "anio": fechas.year,
    "semana_epi": iso.week.values,
    "sexo": np.random.choice(["M", "F"], N_CASOS),
    "edad": np.clip(np.random.normal(32, 18, N_CASOS), 0, 100).astype(int),
    "hospitalizado": np.random.random(N_CASOS) < np.where(clasif == 1, 0.05, np.where(clasif == 2, 0.60, 0.95)),
    "fallecido": np.random.random(N_CASOS) < np.where(clasif == 3, 0.15, 0.001),
})

filas = []
for _, c in canton.iterrows():
    for sem in SEMANAS:
        filas.append((c["id_canton"], ANIO, sem,
                      round(np.random.normal(27, 1.5), 1),
                      round(np.random.gamma(2.0, 45), 1)))
registro_climatico = pd.DataFrame(filas, columns=[
    "id_canton", "anio", "semana_epi", "temp_promedio", "precipitacion_mm"])

N_INT = 150
inicio = pd.to_datetime(np.random.choice(fechas_posibles, N_INT))
duracion = np.random.randint(7, 90, N_INT)
fin = inicio + pd.to_timedelta(duracion, unit="D")
intervencion_preventiva = pd.DataFrame({
    "id_intervencion": range(1, N_INT + 1),
    "id_canton": np.random.choice(canton["id_canton"], N_INT),
    "id_entidad": np.random.choice(entidad_publica["id_entidad"], N_INT),
    "id_tipo": np.random.choice(tipo_intervencion["id_tipo"], N_INT),
    "fecha_inicio": inicio,
    "fecha_fin": fin,
})
intervencion_preventiva.loc[np.random.choice(N_INT, 12, replace=False), "fecha_fin"] = pd.NaT

caso_dengue["fecha_notificacion"] = caso_dengue["fecha_notificacion"].dt.strftime("%Y-%m-%d")
mal_fecha = np.random.choice(N_CASOS, 20, replace=False)
caso_dengue.loc[mal_fecha, "fecha_notificacion"] = pd.to_datetime(
    caso_dengue.loc[mal_fecha, "fecha_notificacion"]).dt.strftime("%d/%m/%Y")

mal_sexo = np.random.choice(N_CASOS, 25, replace=False)
caso_dengue.loc[mal_sexo, "sexo"] = caso_dengue.loc[mal_sexo, "sexo"].str.lower() + " "

caso_dengue.loc[np.random.choice(N_CASOS, 30, replace=False), "sexo"] = np.nan
caso_dengue.loc[np.random.choice(N_CASOS, 25, replace=False), "edad"] = np.nan
registro_climatico.loc[np.random.choice(len(registro_climatico), 20, replace=False), "temp_promedio"] = np.nan

caso_dengue.loc[np.random.choice(N_CASOS, 5, replace=False), "edad"] = np.random.randint(150, 250, 5)

registro_climatico.loc[np.random.choice(len(registro_climatico), 5, replace=False), "precipitacion_mm"] = np.round(np.random.uniform(1500, 3000, 5), 1)

caso_dengue = pd.concat([caso_dengue, caso_dengue.sample(25, random_state=SEMILLA)], ignore_index=True)

tablas = {
    "canton": canton, "entidad_publica": entidad_publica,
    "clasificacion_caso": clasificacion_caso, "tipo_intervencion": tipo_intervencion,
    "caso_dengue": caso_dengue, "registro_climatico": registro_climatico,
    "intervencion_preventiva": intervencion_preventiva,
}
for nombre, df in tablas.items():
    df.to_csv(CSV_DIR / f"{nombre}.csv", index=False)
    df.to_json(JSON_DIR / f"{nombre}.json", orient="records", force_ascii=False, date_format="iso", indent=1)
    print(f"{nombre:25s} {len(df):6d} registros")
