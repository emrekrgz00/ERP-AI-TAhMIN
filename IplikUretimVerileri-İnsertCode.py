import pandas as pd
import pyodbc

# ==============================================================================
# 1. EXCEL DOSYASI VE SAYFA AYARLARI
# ==============================================================================
# Dosya yolunu kendi bilgisayarınıza göre güncelleyebilirsiniz
excel_yolu = r"C:\Users\00emr\OneDrive\Masaüstü\EskiTablolar\3-Tesis.xlsm" 
sayfa_adi = "İşMerkeziOPR"

print("Excel dosyası okunuyor, lütfen bekleyin...")
df_excel = pd.read_excel(excel_yolu, sheet_name=sayfa_adi)

# ==============================================================================
# 2. KOLON EŞLEME (MAPPING) ALANI
# Sol taraf: SQL Server tablonuzdaki kolon adları (Birebir SQL'deki gibi)
# Sağ taraf: Excel dosyanızdaki gerçek sütun başlıkları
# ==============================================================================
kolon_esleme = {
    'Company': 'COMPANY',
    'Plant': 'PLANT',
    'Material': 'MATERIAL',
    'Stext': 'STEXT',
    'Alternum': 'ALTERNUM',
    'AYMOPRNUM': 'AYMOPRNUM',
    'Workcenter': 'WORKCENTER',
    'Workcenter2': 'MaliyetMerkezi', 
    'Operation': 'OPERATION',
    'OperationAciklama': 'OPRACIKLAMA',
    'AYMOPRACIKLAMA': 'AYMOPRACIKLAMA',
    'Hiz': 'HIZ',
    'IgAdedi': 'IG_ADEDI',
    'MakineSayisi': 'MAKINESAYISI',
    'Verim': 'VERIM',
    'Numara': 'Numara',
    'Tür': 'Tür' 
}

# 3. İhtiyacımız olan kolonları seçiyoruz ve adlarını SQL formatına çeviriyoruz
excel_secilecek_kolonlar = list(kolon_esleme.values())
df_filtrelenmis = df_excel[excel_secilecek_kolonlar].copy()
df_filtrelenmis.columns = list(kolon_esleme.keys())

# ==============================================================================
# 4. SQL SERVER BAĞLANTI VE GÜVENLİ YÜKLEME ADIMI
# ==============================================================================
server = r'EMRE\SQLEXPRESS'
database = 'EmreÖzet' 

conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

try:
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    # SQL INSERT Sorgusu (17 adet kolon için 17 adet soru işareti)
    query = """
    INSERT INTO IplikUretimVerileri 
    (Company, Plant, Material, Stext, Alternum, AYMOPRNUM, Workcenter, Workcenter2, Operation, OperationAciklama, AYMOPRACIKLAMA, Hiz, IgAdedi, MakineSayisi, Verim, Numara, Tür)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    print("Verileriniz analiz ediliyor ve SQL Server'a aktarılıyor...")
    
    # Verileri tek tek elden geçirerek veri tipi hatalarını engelliyoruz
    for index, row in df_filtrelenmis.iterrows():
        
        # Her bir hücreyi SQL'in veri tipine uyacak şekilde güvenli hale getiriyoruz
        row_data = [
            None if pd.isna(row['Company']) else str(row['Company']),
            None if pd.isna(row['Plant']) else str(row['Plant']),
            None if pd.isna(row['Material']) else str(row['Material']),
            None if pd.isna(row['Stext']) else str(row['Stext']),
            None if pd.isna(row['Alternum']) else str(row['Alternum']),
            None if pd.isna(row['AYMOPRNUM']) else str(row['AYMOPRNUM']),
            None if pd.isna(row['Workcenter']) else str(row['Workcenter']),
            None if pd.isna(row['Workcenter2']) else str(row['Workcenter2']),
            None if pd.isna(row['Operation']) else str(row['Operation']),
            None if pd.isna(row['OperationAciklama']) else str(row['OperationAciklama']),
            None if pd.isna(row['AYMOPRACIKLAMA']) else str(row['AYMOPRACIKLAMA']),
            None if pd.isna(row['Hiz']) else float(row['Hiz']),
            None if pd.isna(row['IgAdedi']) else int(row['IgAdedi']),
            None if pd.isna(row['MakineSayisi']) else int(row['MakineSayisi']),
            None if pd.isna(row['Verim']) else int(row['Verim']),
            None if pd.isna(row['Numara']) else float(row['Numara']), # Float hatası veren kritik alan
            None if pd.isna(row['Tür']) else str(row['Tür'])
        ]
        
        cursor.execute(query, row_data)
        
    # Tüm satırlar başarıyla işlendiyse veritabanına kalıcı olarak yazıyoruz
    conn.commit()
    print(f"\nBaşarılı! Toplam {len(df_filtrelenmis)} satır veri '{database}' veritabanındaki 'IplikUretimVerileri' tablosuna yüklendi.")

except Exception as e:
    print("\nEyvah, Hata Oluştu:", e)

finally:
    if 'conn' in locals():
        cursor.close()
        conn.close()