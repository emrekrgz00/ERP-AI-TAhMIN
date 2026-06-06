import pandas as pd
import pyodbc

# ==============================================================================
# 1. EXCEL DOSYASI VE SAYFA AYARLARI
# ==============================================================================
excel_yolu = r"C:\Users\00emr\OneDrive\Masaüstü\EskiTablolar\3-Tesis.xlsm" 
sayfa_adi = "ProformaMaliyet" # Excel'deki gerçek sayfa adını buraya yazmayı unutmayın!

print("Maliyet verileri okunuyor...")
df_excel = pd.read_excel(excel_yolu, sheet_name=sayfa_adi)

# ==============================================================================
# 2. KOLON EŞLEME (MAPPING) ALANI
# ==============================================================================
kolon_esleme = {
    'IsMerkezi': 'İş Merkezi',
    'OperasyonKodu': 'Operasyon Kodu',
    'OperasyonNumarasi': 'Operasyon Numarası',
    'OperasyonAciklamasi': 'Operasyon Açıklaması', # <--- Buradaki fazla 'a' harfi silindi, düzeltildi!
    'FiyatBirimi': 'Fiyat Birimi',
    'Fiyat': 'Fiyat',
    'ParaBirimi': 'Para Birimi',
    'Fire': 'Fire'
}

# İhtiyacımız olan kolonları seçip adlarını SQL'e göre değiştiriyoruz
excel_secilecek_kolonlar = list(kolon_esleme.values())
df_filtrelenmis = df_excel[excel_secilecek_kolonlar].copy()
df_filtrelenmis.columns = list(kolon_esleme.keys())

# ==============================================================================
# 3. SQL SERVER BAĞLANTI VE GÜVENLİ YÜKLEME
# ==============================================================================
server = r'EMRE\SQLEXPRESS'
database = 'EmreÖzet' 

conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

try:
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    query = """
    INSERT INTO ProformaMaliyet 
    (IsMerkezi, OperasyonKodu, OperasyonNumarasi, OperasyonAciklamasi, FiyatBirimi, Fiyat, ParaBirimi, Fire)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    print("Verileriniz analiz ediliyor ve SQL Server'a aktarılıyor...")
    
    for index, row in df_filtrelenmis.iterrows():
        row_data = [
            None if pd.isna(row['IsMerkezi']) else str(row['IsMerkezi']),
            None if pd.isna(row['OperasyonKodu']) else str(row['OperasyonKodu']),
            None if pd.isna(row['OperasyonNumarasi']) else str(row['OperasyonNumarasi']),
            None if pd.isna(row['OperasyonAciklamasi']) else str(row['OperasyonAciklamasi']),
            None if pd.isna(row['FiyatBirimi']) else float(row['FiyatBirimi']),
            None if pd.isna(row['Fiyat']) else float(row['Fiyat']),
            None if pd.isna(row['ParaBirimi']) else str(row['ParaBirimi']),
            None if pd.isna(row['Fire']) else float(row['Fire'])
        ]
        
        cursor.execute(query, row_data)
        
    conn.commit()
    print(f"\nBaşarılı! Toplam {len(df_filtrelenmis)} satır veri 'ProformaMaliyet' tablosuna yüklendi.")

except Exception as e:
    print("\nHata Oluştu:", e)

finally:
    if 'conn' in locals():
        cursor.close()
        conn.close()