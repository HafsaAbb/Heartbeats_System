#!/usr/bin/env python3
"""
Script pour consulter et analyser les données de battements cardiaques dans PostgreSQL
Configuration via fichier .env
"""

import psycopg2
import sys
import os
from datetime import datetime
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# ========================================
# CONFIGURATION depuis .env
# ========================================
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'heartbeat_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD'),
    'port': int(os.getenv('DB_PORT', '5432'))
}

# Vérification
if not DB_CONFIG['password']:
    print("✗ ERREUR: DB_PASSWORD non défini dans le fichier .env")
    print("\n→ Créez un fichier .env à la racine du projet")
    print("→ Copiez .env.example et remplissez vos valeurs")
    sys.exit(1)

# ========================================
# Connexion à la base
# ========================================
def get_db_connection():
    """Crée une connexion à PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"✗ Erreur de connexion à PostgreSQL : {e}")
        print(f"\nVérifiez votre fichier .env :")
        print(f"  DB_HOST={DB_CONFIG['host']}")
        print(f"  DB_PORT={DB_CONFIG['port']}")
        print(f"  DB_NAME={DB_CONFIG['database']}")
        print(f"  DB_USER={DB_CONFIG['user']}")
        sys.exit(1)

# ========================================
# Fonctions de consultation
# ========================================

def show_all_statistics():
    """Affiche toutes les statistiques disponibles"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        print("\n" + "="*70)
        print("📊 STATISTIQUES COMPLÈTES")
        print("="*70)
        
        # Total
        cursor.execute("SELECT COUNT(*) FROM heartbeat_records")
        total = cursor.fetchone()[0]
        print(f"\n📈 Total d'enregistrements : {total}")
        
        if total == 0:
            print("Aucune donnée disponible.")
            cursor.close()
            conn.close()
            return
        
        # Globales
        cursor.execute("""
            SELECT AVG(bpm)::NUMERIC(10,1), MIN(bpm), MAX(bpm) 
            FROM heartbeat_records
        """)
        avg, min_bpm, max_bpm = cursor.fetchone()
        print(f"\n🌍 Statistiques globales :")
        print(f"   BPM moyen  : {avg}")
        print(f"   BPM minimum : {min_bpm}")
        print(f"   BPM maximum : {max_bpm}")
        
        # Aujourd'hui
        cursor.execute("""
            SELECT COUNT(*), AVG(bpm)::NUMERIC(10,1), MIN(bpm), MAX(bpm)
            FROM heartbeat_records 
            WHERE date = CURRENT_DATE
        """)
        result = cursor.fetchone()
        today_count, today_avg, today_min, today_max = result
        
        if today_count and today_count > 0:
            print(f"\n📅 Aujourd'hui ({datetime.now().strftime('%Y-%m-%d')}) :")
            print(f"   Enregistrements : {today_count}")
            print(f"   BPM moyen       : {today_avg}")
            print(f"   BPM minimum     : {today_min}")
            print(f"   BPM maximum     : {today_max}")
        
        # Par jour (7 derniers jours)
        cursor.execute("""
            SELECT date, COUNT(*), AVG(bpm)::NUMERIC(10,1), MIN(bpm), MAX(bpm)
            FROM heartbeat_records 
            GROUP BY date
            ORDER BY date DESC
            LIMIT 7
        """)
        
        daily_stats = cursor.fetchall()
        if daily_stats:
            print(f"\n📆 Statistiques par jour (7 derniers jours) :")
            print(f"{'Date':<12} {'Enreg.':<8} {'Moy.':<8} {'Min':<6} {'Max':<6}")
            print("-"*70)
            for stat in daily_stats:
                date, count, avg_d, min_d, max_d = stat
                print(f"{date}   {count:<8} {avg_d:>6}   {min_d:<6} {max_d:<6}")
        
        cursor.close()
        conn.close()
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"✗ Erreur : {e}")

def show_recent(limit=20):
    """Affiche les derniers enregistrements"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(f"""
            SELECT id, date, time, bpm, timestamp
            FROM heartbeat_records 
            ORDER BY id DESC 
            LIMIT {limit}
        """)
        
        records = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if records:
            print("\n" + "="*70)
            print(f"📋 {limit} DERNIERS ENREGISTREMENTS")
            print("="*70)
            print(f"{'ID':<6} {'Date':<12} {'Heure':<10} {'BPM':<6} {'Timestamp':<20}")
            print("-"*70)
            for record in records:
                id_val, date, time, bpm, timestamp = record
                time_str = str(time)[:8] if time else ""
                ts_str = timestamp.strftime("%Y-%m-%d %H:%M:%S") if timestamp else ""
                print(f"{id_val:<6} {date}   {time_str:<10} {bpm:<6} {ts_str:<20}")
            print("="*70 + "\n")
        else:
            print("Aucun enregistrement trouvé.\n")
            
    except Exception as e:
        print(f"✗ Erreur : {e}")

def show_by_date(date_str):
    """Affiche les enregistrements pour une date spécifique (format: YYYY-MM-DD)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, time, bpm
            FROM heartbeat_records 
            WHERE date = %s
            ORDER BY time
        """, (date_str,))
        
        records = cursor.fetchall()
        
        if records:
            # Statistiques du jour
            cursor.execute("""
                SELECT COUNT(*), AVG(bpm)::NUMERIC(10,1), MIN(bpm), MAX(bpm)
                FROM heartbeat_records 
                WHERE date = %s
            """, (date_str,))
            
            count, avg, min_bpm, max_bpm = cursor.fetchone()
            
            print("\n" + "="*70)
            print(f"📅 ENREGISTREMENTS DU {date_str}")
            print("="*70)
            print(f"Nombre : {count} | Moyenne : {avg} | Min : {min_bpm} | Max : {max_bpm}")
            print("-"*70)
            print(f"{'ID':<8} {'Heure':<12} {'BPM':<6}")
            print("-"*70)
            
            for record in records:
                id_val, time, bpm = record
                time_str = str(time)[:8] if time else ""
                print(f"{id_val:<8} {time_str:<12} {bpm:<6}")
            
            print("="*70 + "\n")
        else:
            print(f"\nAucun enregistrement trouvé pour le {date_str}.\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ Erreur : {e}")

def export_to_csv(filename="heartbeat_export.csv"):
    """Exporte toutes les données en CSV"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, timestamp, date, time, bpm
            FROM heartbeat_records 
            ORDER BY id
        """)
        
        records = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if records:
            with open(filename, 'w', encoding='utf8 general ci') as f:
                # En-tête
                f.write("ID,Timestamp,Date,Time,BPM\n")
                
                # Données
                for record in records:
                    id_val, timestamp, date, time, bpm = record
                    ts_str = timestamp.strftime("%Y-%m-%d %H:%M:%S") if timestamp else ""
                    time_str = str(time)[:8] if time else ""
                    f.write(f"{id_val},{ts_str},{date},{time_str},{bpm}\n")
            
            print(f"\n✓ Export réussi : {len(records)} enregistrements → {filename}\n")
        else:
            print("\nAucune donnée à exporter.\n")
            
    except Exception as e:
        print(f"✗ Erreur lors de l'export : {e}")

def delete_old_records(days=30):
    """Supprime les enregistrements plus vieux que X jours"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Compter d'abord
        cursor.execute("""
            SELECT COUNT(*) FROM heartbeat_records 
            WHERE date < CURRENT_DATE - INTERVAL '%s days'
        """, (days,))
        
        count = cursor.fetchone()[0]
        
        if count > 0:
            print(f"\n⚠️  {count} enregistrements de plus de {days} jours seront supprimés.")
            response = input("Confirmer la suppression ? (oui/non) : ")
            
            if response.lower() in ['oui', 'o', 'yes', 'y']:
                cursor.execute("""
                    DELETE FROM heartbeat_records 
                    WHERE date < CURRENT_DATE - INTERVAL '%s days'
                """, (days,))
                
                conn.commit()
                print(f"✓ {count} enregistrements supprimés.\n")
            else:
                print("✗ Suppression annulée.\n")
        else:
            print(f"\nAucun enregistrement de plus de {days} jours trouvé.\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ Erreur : {e}")

# ========================================
# Menu interactif
# ========================================
def show_menu():
    """Affiche le menu principal"""
    print("\n" + "="*70)
    print("  CONSULTATION POSTGRESQL - BATTEMENTS CARDIAQUES")
    print("="*70)
    print("\n1. Afficher toutes les statistiques")
    print("2. Afficher les derniers enregistrements")
    print("3. Afficher les enregistrements d'une date")
    print("4. Exporter en CSV")
    print("5. Supprimer les vieux enregistrements")
    print("0. Quitter")
    print()

def main():
    """Programme principal"""
    
    print("=" * 70)
    print("  CONSULTATION BASE DE DONNÉES - Configuration depuis .env")
    print("=" * 70)
    print()
    
    # Afficher la config (sans mot de passe)
    print("Configuration chargée :")
    print(f"  PostgreSQL: {DB_CONFIG['user']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}")
    print()
    
    # Vérifier la connexion
    try:
        conn = get_db_connection()
        conn.close()
        print("✓ Connexion à PostgreSQL réussie\n")
    except Exception as e:
        print(f"✗ Impossible de se connecter à PostgreSQL")
        sys.exit(1)
    
    while True:
        show_menu()
        choice = input("Votre choix : ").strip()
        
        if choice == "1":
            show_all_statistics()
        elif choice == "2":
            limit = input("Nombre d'enregistrements à afficher (défaut: 20) : ").strip()
            limit = int(limit) if limit.isdigit() else 20
            show_recent(limit)
        elif choice == "3":
            date = input("Date (YYYY-MM-DD) ou appuyez sur Entrée pour aujourd'hui : ").strip()
            if not date:
                date = datetime.now().strftime("%Y-%m-%d")
            show_by_date(date)
        elif choice == "4":
            filename = input("Nom du fichier (défaut: heartbeat_export.csv) : ").strip()
            filename = filename if filename else "heartbeat_export.csv"
            export_to_csv(filename)
        elif choice == "5":
            days = input("Supprimer les données de plus de combien de jours ? (défaut: 30) : ").strip()
            days = int(days) if days.isdigit() else 30
            delete_old_records(days)
        elif choice == "0":
            print("\n👋 Au revoir !\n")
            break
        else:
            print("\n❌ Choix invalide. Réessayez.\n")

if __name__ == "__main__":
    main()
