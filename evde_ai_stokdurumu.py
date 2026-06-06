import pyodbc
import pandas as pd
import time
conn_str = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=EMRE\\SQLEXPRESS;"
    "Database=EvdeAI_Test;"
    "Trusted_Connection=yes;"
)

def stok_kontrol_motoru():
    try:
        conn = pyodbc.connect(conn_str)
    except Exception as e:
        print(f"Veritabanı bağlantı hatası: {e}")
        return

    # Tüm depoların güncel stok durumunu çeken sorgu
    query = """
    SELECT 
        d.DepoAdi,
        s.MalzemeKodu,
        s.MalzemeAdi,
        s.MevcutStok,
        s.SabitKritikStok
    FROM StokDurumu s
    JOIN Depolar d ON s.DepoID = d.DepoID
    """
    
    df_stok = pd.read_sql(query, conn)
    
    print("==================================================")
    print("🔍 AI DEPO VE STOK GÖZALTI SERVİSİ BAŞLATILDI")
    print("==================================================\n")
    
    alarm_sayaci = 0
    
    for index, row in df_stok.iterrows():
        mevcut = row['MevcutStok']
        kritik = row['SabitKritikStok']
        time.sleep(10)
        # Basit bir AI/Kural motoru: Stok doluluk oranını hesaplıyoruz
        # 1.0 tam sınır, altı tehlike, 1.1 ise kritik sınıra %10 yaklaştı demek (Erken Uyarı)
        stok_oran = mevcut / kritik if kritik > 0 else 1
        time.sleep(10)
        if mevcut < kritik:
            alarm_sayaci += 1
            eksik_miktar = kritik - mevcut
            print(f"[KRİTİK STOK ALARMI] -> Depo: {row['DepoAdi']}")
            print(f"Malzeme: {row['MalzemeKodu']} - {row['MalzemeAdi']}")
            print(f"Durum: Mevcut Stok ({mevcut}) < Kritik Sınır ({kritik})")
            print(f"Aksiyon: Acil {eksik_miktar} kg tedarik edilmeli veya diğer depolardan transfer bakılmalı.\n")
   
        elif stok_oran <= 1.15:
            # Yapay zeka yaklaşımı: Henüz kritik sınırın altına düşmedi ama düşmek üzere! (Erken Uyarı)
            print(f"[ERKEN UYARI] -> Depo: {row['DepoAdi']}")
            print(f"Malzeme: {row['MalzemeKodu']} | Stok Kritik Sınıra %15 Yaklaştı.")
            print(f"Güncel Stok: {mevcut} | Kritik Sınır: {kritik}\n")
        time.sleep(30)
    if alarm_sayaci == 0:
        print("Tüm depolardaki 20-30 çeşit iplik stoğu güvenli seviyededir.")
    else:
        print(f"Tarama Tamamlandı: Toplam {alarm_sayaci} adet malzeme için kritik seviye uyarısı verildi.")
        
    conn.close()

if __name__ == "__main__":
    stok_kontrol_motoru()