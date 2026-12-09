import os
from getpass import getpass
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

RAIZ = Path(__file__).resolve().parent.parent
LIMPIO = RAIZ / "datos" / "procesado"
INFORME = RAIZ / "docs" / "practica-ga"
INFORME.mkdir(parents=True, exist_ok=True)

host = os.getenv("PGHOST", "localhost")
puerto = os.getenv("PGPORT", "5432")
usuario = os.getenv("PGUSER", "postgres")
clave = os.getenv("PGPASSWORD") or getpass("Clave de PostgreSQL: ")
base = os.getenv("PGDATABASE", "dengue_db")
motor = create_engine(f"postgresql+psycopg2://{usuario}:{clave}@{host}:{puerto}/{base}")

print("1. Extrayendo datos...")
entidad = pd.read_csv(LIMPIO / "entidad_publica.csv")
clasificacion = pd.read_csv(LIMPIO / "clasificacion_caso.csv")
tipo = pd.read_csv(LIMPIO / "tipo_intervencion.csv")
canton = pd.read_csv(LIMPIO / "canton.csv")
casos = pd.read_csv(LIMPIO / "caso_dengue.csv")
clima = pd.read_csv(LIMPIO / "registro_climatico.csv")
interv = pd.read_csv(LIMPIO / "intervencion_preventiva.csv")

print("2. Transformando...")
casos["fecha_notificacion"] = pd.to_datetime(casos["fecha_notificacion"]).dt.date
casos["hospitalizado"] = casos["hospitalizado"].astype(bool)
casos["fallecido"] = casos["fallecido"].astype(bool)
interv["fecha_inicio"] = pd.to_datetime(interv["fecha_inicio"]).dt.date
interv["fecha_fin"] = pd.to_datetime(interv["fecha_fin"]).dt.date.where(interv["fecha_fin"].notna(), None)

print("3. Cargando en PostgreSQL...")
orden = [("canton", canton), ("entidad_publica", entidad), ("clasificacion_caso", clasificacion),
         ("tipo_intervencion", tipo), ("caso_dengue", casos),
         ("registro_climatico", clima), ("intervencion_preventiva", interv)]

with motor.begin() as con:

    con.execute(text("TRUNCATE " + ", ".join(f"dengue.{n}" for n, _ in orden) + " CASCADE"))
    for nombre, df in orden:
        df.to_sql(nombre, con, schema="dengue", if_exists="append", index=False, method="multi", chunksize=1000)
        print(f"   {nombre:25s} {len(df):6d} registros enviados")

print("4. Verificando con COUNT(*)...")
resultado = []
with motor.connect() as con:
    for nombre, df in orden:
        cargados = con.execute(text(f"SELECT COUNT(*) FROM dengue.{nombre}")).scalar()
        estado = "OK" if cargados == len(df) else "REVISAR"
        resultado.append((nombre, cargados, estado))
        print(f"   {nombre:25s} {cargados:6d}  {estado}")
pd.DataFrame(resultado, columns=["Tabla", "Registros cargados", "Estado"]).to_csv(INFORME / "tabla_carga.csv", index=False)
print("\nETL completado")
