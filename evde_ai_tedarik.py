import pyodbc
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import time

# Evdeki SQLEXPRESS bağlantı ayarınız
conn_str = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=EMRE\\SQLEXPRESS;"
    "Database=EvdeAI_Test;"
    "Trusted_Connection=yes;"
)

def main():
    try:
        conn = pyodbc.connect(conn_str)
    except Exception as e:
        print(f"Veritabanına bağlanılamadı! Sunucu ismini kontrol edin: {e}")
        return

    # 1. Yapay Zekayı Geçmiş Veriyle Eğitme
    query_egitim = """
    SELECT s.Miktar, DATEDIFF(day, s.SiparisTarihi, s.TerminTarihi) AS VerilenTerminSuresi,
           v.DinamikGuvenilirlikSkoru AS GuvenilirlikSkoru,
           CASE WHEN tsl.FiiliTeslimTarihi > s.TerminTarihi THEN 1 ELSE 0 END AS GeciktiMi
    FROM SatinalmaSiparisleri s
    JOIN View_TedarikciPerformans v ON s.TedarikciID = v.TedarikciID
    JOIN Teslimatlar tsl ON s.SiparisID = tsl.SiparisID
    WHERE s.Durum = 'Tamamlandı'
    """
    df_gecmis = pd.read_sql(query_egitim, conn)
    
    X = df_gecmis[['Miktar', 'VerilenTerminSuresi', 'GuvenilirlikSkoru']]
    y = df_gecmis['GeciktiMi']

    print(X)
    print(y)
    time.sleep(100)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    print("Yapay Zeka geçmiş siparişlerden kalıpları başarıyla öğrendi.\n")

    # 2. Canlı Takip (Açık Siparişleri Denetleme)
    query_canli = """
    SELECT s.SiparisID, t.TedarikciAdi, m.MalzemeAdi, s.Miktar,
           DATEDIFF(day, s.SiparisTarihi, s.TerminTarihi) AS VerilenTerminSuresi,
           ISNULL(v.DinamikGuvenilirlikSkoru, 0.5) AS GuvenilirlikSkoru
    FROM SatinalmaSiparisleri s
    JOIN Tedarikciler t ON s.TedarikciID = t.TedarikciID
    JOIN View_TedarikciPerformans v ON t.TedarikciID = v.TedarikciID
    JOIN Malzemeler m ON s.MalzemeID = m.MalzemeID
    WHERE s.Durum = 'Açık'
    """
    df_canli = pd.read_sql(query_canli, conn)

    if not df_canli.empty:
        X_canli = df_canli[['Miktar', 'VerilenTerminSuresi', 'GuvenilirlikSkoru']]
        df_canli['RiskSkoru'] = model.predict_proba(X_canli)[:, 1]

        print("---YAPAY ZEKA TEDARİK GÖZALTI RAPORU ---\n")
        for _, row in df_canli.iterrows():
            if row['RiskSkoru'] >= 0.70:
                print(f"ALARM [KRİTİK RİSK] -> Sipariş ID: {row['SiparisID']}")
                print(f"Firma: {row['TedarikciAdi']} | Ürün: {row['MalzemeAdi']} | Miktar: {row['Miktar']}")
                print(f"AI Tahmini Gecikme Olasılığı: %{row['RiskSkoru']*100:.1f}\n")
            else:
                print(f"GÜVENLİ -> Sipariş ID: {row['SiparisID']} ({row['TedarikciAdi']}) - Risk: %{row['RiskSkoru']*100:.1f}\n")
    
    conn.close()

if __name__ == "__main__":
    main()