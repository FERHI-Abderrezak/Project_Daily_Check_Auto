"""
Configuration centralisée pour l'application de génération de rapports FileWatcher
"""

from datetime import datetime

# === CONFIGURATION OUTLOOK ===
OUTLOOK_FOLDERS = ["Fast", "FileWatcher_ASN1", "FileWatcher_DMP", "FileWatcher"]
FILEWATCHER_SENDERS = {
    "FileWatcher_DMP_EXT@Djezzy.com": "Filewatcher_DMP_EXT",
    "FileWatcher@Djezzy.com": "FileWatcher_Djezzy"
}
COMMERCIAL_FOLDER = "Daily commercial"
COMMERCIAL_SENDER = "DATAWAREHOUSE@otalgerie.com"

# === CONFIGURATION DATES ===
TODAY = datetime.now().date()
REPORT_FILE = f"Daily_check_auto_{TODAY.strftime('%Y%m%d')}.pdf"

# === CONFIGURATION TERADATA ===
TERADATA_CONFIG = {
    "host": "172.16.53.51",
    "user": "d_r1_etlusr",
    "password": "OPS#2018+!+"
}

# === CONFIGURATION SSH/INFORMATICA ===
SSH_CONFIG = {
    "hostname": "172.16.54.106",
    "username": "infadm",
    "password": "OPSetl@5050**",
    "script_path": "/PRODPROJECT/Shell/test_schedule.sh"
}

# === CONFIGURATION SSH/FILEWATCHER ===
FILEWATCHER_SSH_CONFIG = {
    "hostname": "172.16.53.65",
    "username": "fast",
    "password": "FileFast2323++",
    "log_analyzer_path": "/home/fast/log_analyser.sh"
}

# === CONFIGURATION SSH/FILEWATCHER DMP ===
FILEWATCHER_DMP_SSH_CONFIG = {
    "hostname": "10.13.12.70",
    "username": "fast",
    "password": "Djezzy@123",
    "log_analyzer_path": "/home/fast/log_analyser.sh"
}
# === CONFIGURATION SSH/FILEWATCHER DMP_EXT ===
FILEWATCHER_DMP_EXT_SSH_CONFIG = {
    "hostname": "172.16.60.45",
    "username": "fast",
    "password": "Djezzy2024+-",
    "log_analyzer_path": "/home/fast/log_analyser.sh"
}
# === CONFIGURATION PDF ===
PDF_CONFIG = {
    "page_size": "A4",
    "margins": {
        "right": 20,
        "left": 20,
        "top": 25,
        "bottom": 25
    }
}

# === REQUÊTES SQL ===
SQL_QUERIES = {
    "gap_money": """
        LOCKING DBSS_SUPERVISION.TRAFIC_CONTROL FOR ACCESS
        SELECT
        calendar_date as DATE_,
        SUM(CASE WHEN trafic_type ='REVENUE'
        AND source3_type ='BALANCE_NEW'
        AND unit_type = 'MONEY'
        AND payment_type = 'PREP_HYBR' then source3_value else 0 end ) as SOMME_MONEY_BALANCE,
        SUM( case when trafic_type ='REVENUE'
        AND source2_type ='FIG'
        AND unit_type = 'MONEY'
        AND payment_type = 'PREP_HYBR' then source2_value else 0 end ) as SOMME_MONEY_FIG,
        CASE when coalesce(SUM(CASE WHEN trafic_type ='REVENUE'
        AND source3_type ='BALANCE_NEW'
        AND unit_type = 'MONEY'
        AND payment_type = 'PREP_HYBR' then source3_value else 0 end ),0) =0 then null
        else ( CAST((SUM(CASE WHEN trafic_type ='REVENUE'
        AND source3_type ='BALANCE_NEW'
        AND unit_type = 'MONEY'
        AND payment_type = 'PREP_HYBR' then source3_value else 0 end ) -
        SUM( case when trafic_type ='REVENUE'
        AND source2_type ='FIG'
        AND unit_type = 'MONEY'
        AND payment_type = 'PREP_HYBR' then source2_value else 0 end )) as float) /
        cast(SUM(CASE WHEN trafic_type ='REVENUE'
        AND source3_type ='BALANCE_NEW'
        AND unit_type = 'MONEY'
        AND payment_type = 'PREP_HYBR' then source3_value else 0 end ) as float))*100
        END as GAP_SOMME_MONEY
        FROM DBSS_SUPERVISION.TRAFIC_CONTROL
        WHERE calendar_date between date - 13 and date -1
        GROUP BY 1
        ORDER BY 1 DESC;
        """,
    
    "gap_grossadd": """
        SELECT A.date_, 
            B.TOTAL_VENTES - A.TOTAL_GROSSADD as DIFFERENCE,
            (CAST(B.TOTAL_VENTES - A.TOTAL_GROSSADD as float) / CAST(B.TOTAL_VENTES as float)) as GAP,
            A.TOTAL_GROSSADD, 
            B.TOTAL_VENTES
        FROM (
            SELECT CAST(first_call as DATE) as DATE_,
                SUM(CASE WHEN OFFNG_SUBS_TYP in ('prepaid', 'postpaid', 'hybrid') THEN 1 ELSE 0 END) as TOTAL_GROSSADD
            FROM P_EDW_BO_UNIVERSE.DBSS_GROSSADD
            LEFT JOIN P_EDW_BO_UNIVERSE.VW_DBSS_OFFER
            ON P_EDW_BO_UNIVERSE.DBSS_GROSSADD.Offer_ID = P_EDW_BO_UNIVERSE.VW_DBSS_OFFER.OFFNG_KEY
            WHERE P_EDW_BO_UNIVERSE.DBSS_GROSSADD.First_Call BETWEEN CURRENT_DATE - 16 AND CURRENT_DATE - 1 
            AND OFFNG_SUBS_TYP IN ('prepaid', 'postpaid', 'hybrid')
            GROUP BY 1
        ) A 
        LEFT JOIN (
            SELECT CAST(Date_Vente as DATE) as DATE_,
                SUM(CASE WHEN OFFNG_SUBS_TYP in ('prepaid', 'postpaid', 'hybrid') THEN 1 ELSE 0 END) as TOTAL_VENTES
            FROM P_EDW_BO_UNIVERSE.DBSS_SALES
            LEFT JOIN P_EDW_BO_UNIVERSE.VW_DBSS_OFFER
            ON P_EDW_BO_UNIVERSE.DBSS_SALES.Offer_ID = P_EDW_BO_UNIVERSE.VW_DBSS_OFFER.OFFNG_KEY
            WHERE P_EDW_BO_UNIVERSE.DBSS_SALES.Date_Vente BETWEEN CURRENT_DATE - 16 AND CURRENT_DATE - 1 
            AND OFFNG_SUBS_TYP IN ('prepaid', 'postpaid', 'hybrid')
            GROUP BY 1
        ) B ON A.date_ = B.date_
        ORDER BY A.date_ DESC;
        """,
    
    "database_storage": """
        SELECT
            DatabaseName,
            CAST(SUM(MaxPerm - CurrentPerm) / 1024 / 1024 / 1024 AS DECIMAL(10,2)) AS Free_GB,
            CAST(
                (SUM(MaxPerm - CurrentPerm) * 100.0) / NULLIFZERO(SUM(MaxPerm))
                AS DECIMAL(5,1)
            ) || '%' AS Free_Percentage
        FROM dbc.DiskSpaceV
        WHERE DatabaseName IN (
            'P_EDW_OTA',
            'P_STG_CDRHIST',
            'P_EDW_BO_UNIVERSE',
            'GPROD1T_CORE',
            'P_EDW_IDENTIFICATION',
            'P_STG_OTHER',
            'P_STG_DBSS',
            'DBSS_Supervision',
            'CPBLDATA',
            'GPRD1T_BASE',
            'P_STG_CDR',
            'GPRD1T_SRCI',
            'P_STG_SYMPOSIUM',
            'GPRD1T_UTLFW',
            'DBC'
        )
        GROUP BY DatabaseName
        ORDER BY
            (SUM(MaxPerm - CurrentPerm) * 100.0) / NULLIFZERO(SUM(MaxPerm)) ASC;
        """,
    
    "etl_failed_tasks": """
        SELECT * 
        FROM P_TEC_ETL_PRCSS.CDC_PRCSS_EXCTN_LOG 
        WHERE CAST(start_date AS DATE) = CURRENT_DATE 
        AND error_code <> 0
        ORDER BY start_date DESC;
        """,
    
    "commercial_data": """
        SELECT 
         KPI_date                      
        ,cast(KPI_ID as VARCHAR(5)) as KPI_ID                        
        ,KPI_NAME                                                 
        ,PW                            
        ,ACT                           
        ,WOW                                 
        FROM DBSS_SUPERVISION.VW_FP_A_DAILY_FLASH_DASHBOARD
        where KPI_Date = current_date -1
        and kpi_id in (1,2,3,4,9,10,11,12)
        ORDER BY KPI_ID
        """
}

# === SEUILS ET LIMITES ===
THRESHOLDS = {
    "gap_percentage": {
        "ok": 0.05,    # 5% en valeur décimale
        "warning": 0.10, # 10% en valeur décimale
        "critical": 0.10  # 10% en valeur décimale
    },
    "storage_percentage": {
        "critical": 10,
        "warning": 20
    },
    "anomaly_percentage": 10
}


# Add to your config.py file:
EMAIL_CONFIG = {
    "smtp_server": "mail.djezzy.dz",  # e.g., "mail.djezzy.com"
    "smtp_port": 25,
    "sender_email": "abderrezak.ferhi@djezzy.dz",
    "sender_password": "Djezzy2025++"
}

EMAIL_RECIPIENTS = [
    "abderrezak.ferhi@djezzy.com",
    "kamilia.benabdelaziz@djezzy.com"
]