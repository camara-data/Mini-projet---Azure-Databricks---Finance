# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# =====================================================
# 1. IMPORTER LES BIBLIOTHÈQUES ET CRÉER LES WIDGETS
# =====================================================

import ast
import json
from datetime import datetime

# Supprimer les widgets existants pour éviter les conflits
for widget_name in ["run_id", "table_metadata"]:
    try:
        dbutils.widgets.remove(widget_name)
    except:
        pass


dbutils.widgets.text(
    "run_id",
    "20261217002",
    "Run ID"
)


dbutils.widgets.text(
    "table_metadata",
    "{'table_id': '7', "
    "'table_name': 'customer_360', "
    "'source_system': 'SILVER', "
    "'source_schema': '', "
    "'source_table': '', "
    "'source_path': '', "
    "'target_layer': 'gold', "
    "'bronze_schema': '', "
    "'silver_schema': '', "
    "'gold_schema': 'gold', "
    "'active_flag': 'True', "
    "'load_order': '1', "
    "'created_at': '2026-12-16 13:03:22'}",
    "Table Metadata"
)

# Récupération des widgets
run_id_str = dbutils.widgets.get("run_id")
table_metadata_str = dbutils.widgets.get("table_metadata")

if not run_id_str or not table_metadata_str:
    raise ValueError("run_id and table_metadata are required")

run_id = int(run_id_str)
table_metadata = ast.literal_eval(table_metadata_str)

table_id = int(table_metadata["table_id"])
table_name = table_metadata["table_name"]

start_time = datetime.utcnow()

print("Run ID:", run_id)
print("Table ID:", table_id)
print("Table Name:", table_name)

# COMMAND ----------

# MAGIC %sql
# MAGIC create schema if not exists banking.gold;

# COMMAND ----------

entry_exists = spark.sql(f"""
    SELECT 1
    FROM banking.metadata.pipeline_runs
    WHERE run_id = {run_id}
    AND table_id = {table_id}
""").count() > 0

if entry_exists:
    
    spark.sql(f"""
        UPDATE banking.metadata.pipeline_runs
        SET
            layer = 'Gold',
            start_time = TIMESTAMP('{start_time}'),
            end_time = NULL,
            status = 'INPROGRESS',
            number_of_records = NULL,
            error_message = NULL
        WHERE run_id = {run_id}
        AND table_id = {table_id}
    """)

else:

    spark.sql(f"""
        INSERT INTO banking.metadata.pipeline_runs
        VALUES (
            {run_id},
            {table_id},
            'Gold',
            TIMESTAMP('{start_time}'),
            NULL,
            'INPROGRESS',
            NULL,
            NULL
        )
    """)

print("Audit entry created / updated")

# COMMAND ----------

# =====================================================
# 4. TROUVER LE NOTEBOOK DE TRANSFORMATION GOLD
# =====================================================

# Correspondance table Gold -> notebook (noms français)
GOLD_NOTEBOOKS = {
    "customer_360": "Vue_client_360",
    "branch_performance": "Performance_agence",
    "daily_bank_kpi": "Indicateurs_journaliers_banque",
    "risk_customer_summary": "Résumé_risques_clients",
    "transaction_channel_summary": "Résumé_transactions_par_canal"
}

if table_name not in GOLD_NOTEBOOKS:
    raise ValueError(
        f"Aucun notebook de transformation pour la table : {table_name}"
    )

notebook_name = GOLD_NOTEBOOKS[table_name]

notebook_path = f"Gold_transformation/{notebook_name}"

print("Notebook to execute:", notebook_path)

# COMMAND ----------

status = "SUCCESS"
error_message = None
records = None

try:

    result = dbutils.notebook.run(
        notebook_path,
        timeout_seconds=0
    )

    # Le notebook enfant retourne le nombre de lignes
    if result is not None and str(result).strip() != "":
        records = int(result)

    print("Notebook completed successfully")
    print("Records:", records)

except Exception as e:

    status = "FAILED"
    error_message = str(e)

    print("Notebook failed")
    print(error_message)

# COMMAND ----------

end_time = datetime.utcnow()

spark.sql(f"""
    UPDATE banking.metadata.pipeline_runs
    SET
        end_time = TIMESTAMP('{end_time}'),
        status = '{status}',
        number_of_records = {records if records is not None else 'NULL'},
        error_message = {f"'{error_message}'" if error_message else 'NULL'}
    WHERE run_id = {run_id}
    AND table_id = {table_id}
""")

print("Audit table updated")

# COMMAND ----------

if status == "FAILED":
    raise Exception(error_message)
