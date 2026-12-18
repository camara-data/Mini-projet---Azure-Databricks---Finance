# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# =====================================================
# 1. CRÉATION DES WIDGETS ET LECTURE DES PARAMÈTRES
# =====================================================

# Supprimer le widget existant pour éviter les conflits
try:
    dbutils.widgets.remove("run_id")
except:
    pass

dbutils.widgets.text(
    "run_id",
    "20261217003",
    "Run ID"
)

# Récupération et validation des widgets
run_id_str = dbutils.widgets.get("run_id")

if not run_id_str or not run_id_str.strip():
    raise ValueError("run_id est requis")

run_id = int(run_id_str.strip())

print("Run ID:", run_id)

# COMMAND ----------

# DBTITLE 1,Extract pipeline run audit details (fixed alias syntax)
# =====================================================
# 2. RÉCUPÉRATION DE L'AUDIT DU RUN (pipeline_runs)
# =====================================================

audit_df = spark.sql(f"""
SELECT
    p.table_id AS Table_ID,
    t.table_name AS Table_Name,
    p.layer AS Layer,
    p.start_time AS Start_Time,
    p.end_time AS End_Time,
    p.status AS Status,
    p.number_of_records AS Number_Of_Records,
    p.error_message AS Error_Message
FROM banking.metadata.pipeline_runs p
LEFT JOIN banking.metadata.tables t
    ON p.table_id = t.table_id
WHERE p.run_id = {run_id}
ORDER BY p.table_id
""")

if audit_df.count() == 0:
    raise ValueError(f"Aucune entrée d'audit trouvée pour run_id = {run_id}")

display(audit_df)

# COMMAND ----------

# =====================================================
# 3. CALCUL DU STATUT GLOBAL DU RUN
# =====================================================

from pyspark.sql.functions import col

total = audit_df.count()
failed = audit_df.filter(col("status") != "SUCCESS").count()

if failed > 0:
    overall_status = "FAILED"
else:
    overall_status = "SUCCESS"

print("Total Tables:", total)
print("Failed Tables:", failed)
print("Overall Status:", overall_status)

# COMMAND ----------

# =====================================================
# 4. CONSTRUCTION DU TABLEAU HTML
# =====================================================

pdf = audit_df.toPandas()

html_table = pdf.to_html(
    index=False,
    border=1,
    justify="center",
    classes="table table-striped"
)

print(html_table)

# COMMAND ----------

# =====================================================
# 5. CONSTRUCTION DU CORPS DE L'EMAIL
# =====================================================

body = f"""
<html>
<body>

<p><b>This is an auto-generated email. Please do not reply.</b></p>

<p>
End-to-end run for <b>Source → Bronze → Silver → Gold</b> layers has completed.
Below is the execution summary:
</p>

<br>

{html_table}

<br>

<p>
For any queries please reach out to:
<b>databeli13@gmail.com</b>
</p>

<br>

<p>
Thanks<br>
<b>Banking Support Team</b>
</p>

</body>
</html>
"""

print(body)

# COMMAND ----------

# =====================================================
# 6. CONSTRUCTION DU SUJET DE L'EMAIL
# =====================================================

subject = f"NeoBank | {overall_status} | End to End Run"

print(subject)

# COMMAND ----------

# =====================================================
# 7. RÉCUPÉRATION DU SECRET GMAIL
# =====================================================

secret_scope_name = "banking-scope"
secret_key_name = "gmail_api_key"

try:
    gmail_api_key = dbutils.secrets.get(
        scope=secret_scope_name,
        key=secret_key_name
    )
    print("Secret gmail_api_key récupéré avec succès.")
except Exception as e:
    raise ValueError(
        f"Secret '{secret_key_name}' introuvable dans le scope '{secret_scope_name}'. "
        "Ajoutez-le avec : databricks secrets put-secret banking-scope gmail_api_key "
        "(valeur = App Password Gmail, sans espaces)."
    ) from e

# COMMAND ----------

# =====================================================
# 8. ENVOI DE L'EMAIL VIA SMTP GMAIL
# =====================================================

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Gmail account
EMAIL = "cmamadoumouctar@gmail.com"
APP_PASSWORD = gmail_api_key

# Receiver
to_email = "cmamadoumouctar@gmail.com"

# Create message
msg = MIMEMultipart()
msg["From"] = EMAIL
msg["To"] = to_email
msg["Subject"] = subject

msg.attach(MIMEText(body, "html"))

try:
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(EMAIL, APP_PASSWORD)
        server.send_message(msg)

    print("✅ Email sent successfully!")

except Exception as e:
    print("❌ Error sending email:", e)
